"""Experimental omitted-observation predicates; production adapter is unchanged."""
import itertools

from src.analysis.cache import OPERATORS_BY_TYPE
from src.protocols.redisraft import RedisRaftProtocol, _MSG_CLASSES, _node_id, _parse_events


SEND_TYPES = {key: type('Send'+cls.__name__, (cls,), {}) for key,cls in _MSG_CLASSES.items()}


class ProcessStart:
    def __init__(self, params):
        self.node = _node_id(params['i'])


class ProcessStop(ProcessStart):
    pass


class AppendEntriesPayload:
    def __init__(self, params):
        entries = params['entries']
        terms = [entry['Term'] for entry in entries]
        if not terms or any(type(t) is not int for t in terms):
            raise ValueError('Invalid nonempty entry terms')
        self.node = _node_id(params['to'])
        self.first_term, self.last_term = terms[0], terms[-1]
        self.min_term, self.max_term = min(terms), max(terms)
        self.entries_count = len(terms)


def stream_node(message):
    if hasattr(message, 'to'):
        return message.to
    if hasattr(message, 'node'):
        return message.node
    return message.leader


def added_events(events):
    result = []
    for i,event in enumerate(events):
        name,params = event.get('Name',''),event.get('Params') or {}
        if name == 'SendMessage':
            if params.get('type') not in SEND_TYPES:
                raise ValueError('Unknown send type')
            message = SEND_TYPES[params['type']](params)
        elif name in ('Add','Remove'):
            message = (ProcessStart if name=='Add' else ProcessStop)(params)
        elif name == 'DeliverMessage' and params.get('type') == 'MsgApp' and params.get('entries'):
            message = AppendEntriesPayload(params)
        else:
            continue
        message.event_index = i
        result.append(message)
    return result


class ObservationGrammar:
    """Same-pair <=2 comparisons; additions interact with baseline or same family.

    Send events remain separate types and use destination scheduler streams.
    Payload views are absent for empty entries; no invented sentinel terms.
    Multiple representations of the same event cannot form an ordered pair.
    """
    def __init__(self):
        base = RedisRaftProtocol().get_fields()
        fields = list(base)
        families = {}
        for key,cls in SEND_TYPES.items():
            families[cls] = 'sends'
            fields += [(cls,field,kind) for old,field,kind in base if old is _MSG_CLASSES[key]]
        for cls in (ProcessStart, ProcessStop):
            families[cls] = 'lifecycle'
            fields.append((cls,'node','rid'))
        families[AppendEntriesPayload] = 'payload'
        fields += [(AppendEntriesPayload,'node','rid'),(AppendEntriesPayload,'entries_count','count')]
        fields += [(AppendEntriesPayload,name,'log_term') for name in ('first_term','last_term','min_term','max_term')]
        types = sorted({row[0] for row in fields},key=lambda c:c.__name__)
        self.tables = {}
        self.family_by_name = {}
        for left,right in itertools.product(types,repeat=2):
            involved = {families[c] for c in (left,right) if c in families}
            if len(involved) != 1:
                continue
            family = next(iter(involved))
            atoms = [(lf,rf,op) for lc,lf,lt in fields if lc is left
                     for rc,rf,rt in fields if rc is right and lt==rt
                     for op in OPERATORS_BY_TYPE[lt]]
            combinations = [()] + [(i,) for i in range(len(atoms))]
            combinations += [(i,j) for i,j in itertools.combinations(range(len(atoms)),2)
                             if atoms[i][:2] != atoms[j][:2]]
            names = [f'extra/{family}/{left.__name__}->{right.__name__}:' +
                     (' AND '.join(f'{atoms[i][0]} {atoms[i][2].__name__} {atoms[i][1]}' for i in combo)
                      if combo else 'exists') for combo in combinations]
            dependent = [sum(1<<k for k,combo in enumerate(combinations) if i in combo)
                         for i in range(len(atoms))]
            self.tables[left,right] = (atoms,names,dependent,(1<<len(names))-1)
            self.family_by_name.update({name:family for name in names})
        self.names = sorted(self.family_by_name)

    def evaluate(self,events):
        messages = _parse_events(events) + added_events(events)
        messages.sort(key=lambda m:m.event_index)
        truth = {}
        for node in range(3):
            stream = [m for m in messages if stream_node(m)==node]
            for pos,right in enumerate(stream):
                for left in stream[:pos]:
                    key = type(left),type(right)
                    if left.event_index == right.event_index or key not in self.tables:
                        continue
                    atoms,names,dependent,full = self.tables[key]
                    previous = truth.setdefault(key,0)
                    if previous==full:
                        continue
                    hits=full
                    for (lf,rf,op),mask in zip(atoms,dependent):
                        if not op(getattr(left,lf),getattr(right,rf)):
                            hits &= ~mask
                    truth[key] = previous|hits
        true,observed=set(),set()
        for key,mask in truth.items():
            names=self.tables[key][1]
            observed.update(names)
            while mask:
                bit=mask & -mask
                true.add(names[bit.bit_length()-1])
                mask ^= bit
        return true,observed

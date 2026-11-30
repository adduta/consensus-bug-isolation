"""Conservative equality of PBFT message bodies for sender support.

Object key order is irrelevant. The outer replica-id is sender metadata;
nested signer identities are evidence and are retained. A ViewChange's
prepared-proofs encodes a map keyed by sequence number, so only that list is
sorted, and only with unique integer keys. Duplicate/malformed entries retain
their order. Other arrays retain order: the harness can take the first proposal
in a certificate, the first tied checkpoint proof, or emit NewView proposals
in list order. Equality does not establish that a certificate is valid.

All other fields, including unknown fields, missing/null distinctions, digest,
client and timestamp, are preserved. No value is defaulted for equality.
"""
import json


def _canonical(value):
    if isinstance(value, dict):
        result = {key: _canonical(item) for key, item in value.items()}
        if value.get('type') == 'VIEW-CHANGE':
            proofs = result.get('prepared-proofs')
            if isinstance(proofs, list) and all(
                isinstance(proof, dict) and type(proof.get('seq-number')) is int
                for proof in proofs
            ):
                keys = [proof['seq-number'] for proof in proofs]
                if len(keys) == len(set(keys)):
                    result['prepared-proofs'] = sorted(proofs, key=lambda p: p['seq-number'])
        return result
    if isinstance(value, list):
        return [_canonical(item) for item in value]
    return value


def message_body_key(message):
    """Take an immutable snapshot, excluding only the outer sender field."""
    body = {key: value for key, value in message.items() if key != 'replica-id'}
    return json.dumps(_canonical(body), sort_keys=True, separators=(',', ':'),
                      ensure_ascii=True, allow_nan=False)


class SemanticMessage:
    __slots__ = ('_body_key',)

    def __eq__(self, other):
        return type(self) is type(other) and self._body_key == other._body_key

    def __hash__(self):
        return hash((type(self), self._body_key))

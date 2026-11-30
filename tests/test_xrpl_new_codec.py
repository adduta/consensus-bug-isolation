"""Small synthetic wire fixtures; no raw recordings or private key material."""
import pytest
from xrpl.core import addresscodec, binarycodec

from src.protocols.xrpl_new_codec import PacketError, PROTO_CLASSES, decode_packet, public_key

KEY = bytes.fromhex('02' + '11' * 32)


def frame(kind, message):
    body = message.SerializePartialToString()
    return (len(body).to_bytes(4, 'big') + kind.to_bytes(2, 'big') + body).hex()


def proposal(**overrides):
    fields = dict(proposeSeq=1, currentTxHash=b't' * 32, nodePubKey=KEY,
                  closeTime=845417766, signature=b'synthetic', previousledger=b'l' * 32)
    fields.update(overrides)
    return PROTO_CLASSES['TMProposeSet'](**fields)


def validation(**overrides):
    fields = dict(Flags=0x80000001, LedgerHash='AA' * 32, LedgerSequence=5,
                  SigningTime=123, SigningPubKey=KEY.hex(), ConsensusHash='BB' * 32,
                  Signature='112233')
    fields.update(overrides)
    return PROTO_CLASSES['TMValidation'](validation=bytes.fromhex(binarycodec.encode(fields)))


def test_proposal_and_close_time_mutation():
    before = decode_packet(frame(33, proposal()))
    after = decode_packet(frame(33, proposal(closeTime=0)))
    assert before.fields['close_time'] == 845417766
    assert after.fields['close_time'] == 0
    assert before.fields['transaction_hash'] == after.fields['transaction_hash'] == b't' * 32
    assert before.fields['previous_ledger'] == after.fields['previous_ledger'] == b'l' * 32
    assert before.author_key == KEY and before.missing == ()


def test_inner_validation_and_flags():
    before = decode_packet(frame(41, validation()))
    after = decode_packet(frame(41, validation(Flags=0x88000001)))
    assert before.fields['flags'] == 0x80000001
    assert after.fields['flags'] == 0x88000001
    assert after.fields['ledger_sequence'] == 5
    assert after.fields['ledger_hash'] == bytes.fromhex('AA' * 32)
    assert after.author_key == KEY


def test_missing_fields_do_not_become_protobuf_defaults():
    p = proposal()
    p.ClearField('closeTime')
    decoded = decode_packet(frame(33, p))
    assert decoded.fields['close_time'] is None and 'closeTime' in decoded.missing
    v = PROTO_CLASSES['TMValidation'](validation=bytes.fromhex(binarycodec.encode({'Flags': 0})))
    decoded = decode_packet(frame(41, v))
    assert decoded.fields['flags'] == 0
    assert decoded.fields['ledger_sequence'] is None and decoded.author_key is None


@pytest.mark.parametrize('payload,code', [('', 'invalid_hex'), ('abz0', 'invalid_hex'),
    ('00', 'short_frame'), ('000000010021', 'frame_length_mismatch'),
    ('800000000021', 'unsupported_frame'), ('000000000001', 'unsupported_message'),
    ('000000010021ff', 'malformed_protobuf')])
def test_malformed_framing_and_bodies(payload, code):
    with pytest.raises(PacketError, match=code):
        decode_packet(payload)


def test_type_and_hash_validation():
    with pytest.raises(PacketError, match='type_mismatch'):
        decode_packet(frame(33, proposal()), 'TMValidation')
    with pytest.raises(PacketError, match='hash_length'):
        decode_packet(frame(33, proposal(currentTxHash=b'')))
    with pytest.raises(PacketError, match='malformed_or_noncanonical_validation'):
        decode_packet(frame(41, PROTO_CLASSES['TMValidation'](validation=b'\x22\xff')))
    v = validation()
    v.validation += b'\xe1\x00'
    with pytest.raises(PacketError, match='noncanonical'):
        decode_packet(frame(41, v))


def test_public_key_representations():
    encoded = addresscodec.encode_node_public_key(KEY)
    assert public_key(encoded) == public_key(KEY.hex().upper()) == public_key(KEY) == KEY
    with pytest.raises(PacketError):
        public_key(encoded[:-1] + ('r' if encoded[-1] != 'r' else 'p'))
    with pytest.raises(PacketError):
        public_key(b'bad')

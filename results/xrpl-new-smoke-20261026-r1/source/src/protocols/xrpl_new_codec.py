"""Strict XRPL trace framing and public-identity decoding; no signature checks.

Protobuf field numbers/types were reviewed against the supplied ripple_pb2.py
(protos/ripple.proto, generated with 5.26.1). Only the two network messages used
by this adapter are declared here. No executable dataset helper is imported.
"""
from dataclasses import dataclass
import re

from google.protobuf import descriptor_pb2, descriptor_pool, message_factory
from google.protobuf.message import DecodeError
from xrpl.core import addresscodec, binarycodec


class PacketError(ValueError):
    """Stable, non-secret error code suitable for audit records."""


def _message_classes():
    file = descriptor_pb2.FileDescriptorProto(name='xrpl_new.proto', package='xrpl_new', syntax='proto2')
    # name, number, protobuf scalar type (12=bytes, 13=uint32, 8=bool), label
    definitions = {
        'TMProposeSet': [('proposeSeq', 1, 13, 2), ('currentTxHash', 2, 12, 2),
                         ('nodePubKey', 3, 12, 2), ('closeTime', 4, 13, 2),
                         ('signature', 5, 12, 2), ('previousledger', 6, 12, 2),
                         ('checkedSignature', 7, 8, 1), ('addedTransactions', 10, 12, 3),
                         ('removedTransactions', 11, 12, 3), ('hops', 12, 13, 1)],
        'TMValidation': [('validation', 1, 12, 2), ('checkedSignature', 2, 8, 1),
                         ('hops', 3, 13, 1)],
    }
    for name, fields in definitions.items():
        message = file.message_type.add(name=name)
        for field_name, number, field_type, label in fields:
            message.field.add(name=field_name, number=number, type=field_type, label=label)
    pool = descriptor_pool.DescriptorPool()
    pool.Add(file)
    return {name: message_factory.GetMessageClass(pool.FindMessageTypeByName('xrpl_new.' + name))
            for name in definitions}


PROTO_CLASSES = _message_classes()
TYPES = {33: 'TMProposeSet', 41: 'TMValidation'}


def public_key(value):
    """Normalize public node keys from XRPL Base58Check or compressed hex/bytes."""
    try:
        if isinstance(value, bytes):
            raw = value
        elif re.fullmatch(r'[0-9a-fA-F]{66}', value or ''):
            raw = bytes.fromhex(value)
        else:
            raw = addresscodec.decode_node_public_key(value)
        if len(raw) != 33 or raw[0] not in (2, 3, 0xED):
            raise ValueError('shape')
        return raw
    except Exception as error:
        raise PacketError('invalid_public_key') from error


@dataclass(frozen=True)
class Decoded:
    kind: str
    fields: dict
    author_key: bytes | None
    missing: tuple[str, ...]


def decode_packet(packet, expected_type=None):
    """Decode exactly one uncompressed six-byte-header frame.

    Missing fields stay None. Malformed bytes, lengths, types and noncanonical
    validation objects raise explicit errors. No original-packet fallback exists.
    """
    if not isinstance(packet, str) or not re.fullmatch(r'(?:[0-9a-fA-F]{2})+', packet):
        raise PacketError('invalid_hex')
    raw = bytes.fromhex(packet)
    if len(raw) < 6:
        raise PacketError('short_frame')
    length = int.from_bytes(raw[:4], 'big')
    if length & 0xFC000000:
        raise PacketError('unsupported_frame_flags_or_compression')
    if length != len(raw) - 6:
        raise PacketError('frame_length_mismatch')
    kind = TYPES.get(int.from_bytes(raw[4:6], 'big'))
    if kind is None:
        raise PacketError('unsupported_message_type')
    if expected_type is not None and expected_type.lower() != kind.lower():
        raise PacketError('message_type_mismatch')
    message = PROTO_CLASSES[kind]()
    try:
        message.ParseFromString(raw[6:])
    except DecodeError as error:
        raise PacketError('malformed_protobuf') from error
    missing = list(message.FindInitializationErrors())
    if kind == 'TMProposeSet':
        names = dict(close_time='closeTime', previous_ledger='previousledger',
                     propose_seq='proposeSeq', transaction_hash='currentTxHash')
        fields = {name: getattr(message, proto) if message.HasField(proto) else None
                  for name, proto in names.items()}
        author = public_key(message.nodePubKey) if message.HasField('nodePubKey') else None
    else:
        names = dict(consensus_hash='ConsensusHash', flags='Flags', ledger_hash='LedgerHash',
                     ledger_sequence='LedgerSequence', signing_time='SigningTime')
        decoded = {}
        if message.HasField('validation'):
            try:
                encoded = message.validation.hex().upper()
                decoded = binarycodec.decode(encoded)
                # The library otherwise accepts trailing bytes after ObjectEndMarker
                # and collapses duplicate fields. Require lossless canonical input.
                if not encoded or binarycodec.encode(decoded) != encoded:
                    raise ValueError('noncanonical')
            except Exception as error:
                raise PacketError('malformed_or_noncanonical_validation') from error
        fields = {name: decoded.get(proto) for name, proto in names.items()}
        for name in ('consensus_hash', 'ledger_hash'):
            if fields[name] is not None:
                fields[name] = bytes.fromhex(fields[name])
        author = public_key(decoded['SigningPubKey']) if 'SigningPubKey' in decoded else None
        missing.extend(proto for proto in names.values() if proto not in decoded)
        if author is None:
            missing.append('SigningPubKey')
    for name in ('previous_ledger', 'transaction_hash', 'consensus_hash', 'ledger_hash'):
        value = fields.get(name)
        if value is not None and len(value) != 32:
            raise PacketError('invalid_hash_length:' + name)
    return Decoded(kind, fields, author, tuple(missing))

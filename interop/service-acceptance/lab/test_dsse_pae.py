"""Isolated DSSE signature-layer experiment, not a general envelope verifier.
Source: https://github.com/secure-systems-lab/dsse/blob/master/protocol.md v1.0.2.
No integration with SAC or claim of native upstream implementation.
"""
import base64
import unittest
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.asymmetric import ec, ed25519, utils
from cryptography.hazmat.primitives import hashes

def pae(payload_type, body):
    t=payload_type.encode('utf-8')
    return b'DSSEv1 '+str(len(t)).encode('ascii')+b' '+t+b' '+str(len(body)).encode('ascii')+b' '+body

class DSSESignatureExperiment(unittest.TestCase):
    def test_published_pae(self):
        self.assertEqual(pae('http://example.com/HelloWorld',b'hello world'),b'DSSEv1 29 http://example.com/HelloWorld 11 hello world')

    def test_published_ecdsa_signature(self):
        # Public coordinates and raw signature from DSSE v1.0.2 test vector.
        x=46950820868899156662930047687818585632848591499744589407958293238635476079160
        y=5640078356564379163099075877009565129882514886557779369047442380624545832820
        key=ec.EllipticCurvePublicNumbers(x,y,ec.SECP256R1()).public_key()
        raw=base64.b64decode('A3JqsQGtVsJ2O2xqrI5IcnXip5GToJ3F+FnZ+O88SjtR6rDAajabZKciJTfUiHqJPcIAriEGAHTVeCUjW2JIZA==',validate=True)
        sig=utils.encode_dss_signature(int.from_bytes(raw[:32],'big'),int.from_bytes(raw[32:],'big'))
        key.verify(sig,pae('http://example.com/HelloWorld',b'hello world'),ec.ECDSA(hashes.SHA256()))

    def test_type_substitution(self):
        key=ed25519.Ed25519PrivateKey.generate()
        body=b'{"outcome":"ACCEPTED"}'
        t='https://example.invalid/acceptance/v1'
        sig=key.sign(pae(t,body))
        key.public_key().verify(sig,pae(t,body))
        with self.assertRaises(InvalidSignature):
            key.public_key().verify(sig,pae('https://example.invalid/execution/v1',body))

    def test_body_substitution(self):
        key=ed25519.Ed25519PrivateKey.generate()
        t='https://example.invalid/acceptance/v1'
        sig=key.sign(pae(t,b'A'))
        with self.assertRaises(InvalidSignature):
            key.public_key().verify(sig,pae(t,b'B'))

    def test_untrusted_key(self):
        key=ed25519.Ed25519PrivateKey.generate()
        other=ed25519.Ed25519PrivateKey.generate()
        payload=pae('https://example.invalid/acceptance/v1',b'A')
        sig=other.sign(payload)
        with self.assertRaises(InvalidSignature):
            key.public_key().verify(sig,payload)

    def test_utf8_byte_length(self):
        self.assertEqual(pae('é',b'A'),b'DSSEv1 2 '+bytes([195,169])+b' 1 A')

import unittest, hashlib
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from sac import encode
from signed_grants import assess_signed

class Integration(unittest.TestCase):
    def test_acceptance_context(self):
        root=Ed25519PrivateKey.generate()
        key=Ed25519PrivateKey.generate()
        files={'agreement':b'agreement A','receipt':b'execution t1','output':b'delivered bytes'}
        ctx=dict(schema='sac-lab-v1',agreement_revision='A',transaction='t1',acceptor='buyer',**{k+'_digest':hashlib.sha256(v).hexdigest() for k,v in files.items()})
        b=dict(schema='sac-grants-v1',as_of=12,expires=18,grants={'k':dict(public=key.public_key().public_bytes_raw().hex(),acceptor='buyer',agreement_digest=ctx['agreement_digest'],transaction='t1',valid_from=10,valid_until=20,revoked_at=None)})
        s=dict(body=b,signature=root.sign(encode(b)).hex())
        pin=hashlib.sha256(encode(s)).hexdigest()
        body=dict(ctx,kid='k',outcome='ACCEPTED')
        claim=dict(body=body,signature=key.sign(encode(body)).hex())
        def check(claims,context=ctx,artifacts=files):
            return assess_signed(claims,context,s,root.public_key(),pin,artifacts,15)
        self.assertEqual(check([claim]),'ACCEPTED')
        self.assertEqual(check([]),'UNKNOWN')
        self.assertEqual(check([claim],dict(ctx,agreement_revision='B')),'CONTEXT_MISMATCH')
        self.assertEqual(check([claim],artifacts=dict(files,output=b'changed')),'ARTIFACT_MISMATCH')

// Restricted to the canonical ASCII synthetic corpus; not a general wire parser.
package main

import (
    "crypto/ed25519"
    "crypto/sha256"
    "encoding/base64"
    "encoding/hex"
    "encoding/json"
    "fmt"
)

type signedBody struct {
    Body json.RawMessage `json:"body"`
    Signature string `json:"signature"`
}
type grant struct {
    Public string `json:"public"`
    Acceptor string `json:"acceptor"`
    AgreementDigest string `json:"agreement_digest"`
    Transaction string `json:"transaction"`
    ValidFrom int `json:"valid_from"`
    ValidUntil int `json:"valid_until"`
    RevokedAt *int `json:"revoked_at"`
}
type snapshotBody struct {
    Schema string `json:"schema"`
    AsOf int `json:"as_of"`
    Expires int `json:"expires"`
    Grants map[string]grant `json:"grants"`
}
type innerFacts struct {
    SnapshotPin bool `json:"snapshot_pin_matches"`
    RootSignature bool `json:"root_signature_valid"`
    PolicyPin bool `json:"policy_pin_matches"`
    ClaimSignature bool `json:"claim_signature_valid"`
    Context bool `json:"claim_context_matches"`
    Scope bool `json:"grant_scope_matches"`
    Active bool `json:"grant_active"`
    Artifacts bool `json:"artifact_digests_match"`
    Outcome string `json:"claim_outcome"`
}
func hash(raw []byte) string { return fmt.Sprintf("%x",sha256.Sum256(raw)) }
func sigOK(pub, sig string, data []byte) bool {
    k,e:=hex.DecodeString(pub); s,f:=hex.DecodeString(sig)
    return e==nil && f==nil && len(k)==ed25519.PublicKeySize && len(s)==ed25519.SignatureSize && ed25519.Verify(ed25519.PublicKey(k),data,s)
}
func inner(ev evidence, a anchors, payload []byte) innerFacts {
    r:=innerFacts{Outcome:"UNKNOWN"}
    r.SnapshotPin=hash(ev.Snapshot)==a.SnapshotPin
    r.PolicyPin=hash(ev.Policy)==a.PolicyPin
    var snap,claim signedBody
    var sb snapshotBody
    var body map[string]string
    if json.Unmarshal(ev.Snapshot,&snap)!=nil || json.Unmarshal(snap.Body,&sb)!=nil || json.Unmarshal(payload,&claim)!=nil || json.Unmarshal(claim.Body,&body)!=nil {return r}
    r.RootSignature=sigOK(a.Root,snap.Signature,snap.Body)
    if !r.SnapshotPin || !r.RootSignature || sb.Schema!="sac-grants-v1" {return r}
    g,ok:=sb.Grants[body["kid"]]
    if !ok {return r}
    r.ClaimSignature=sigOK(g.Public,claim.Signature,claim.Body)
    r.Context=len(a.Context)==7 && len(body)==len(a.Context)+2
    for k,v:=range a.Context {if body[k]!=v {r.Context=false}}
    r.Scope=g.Acceptor==a.Context["acceptor"] && g.AgreementDigest==a.Context["agreement_digest"] && g.Transaction==a.Context["transaction"]
    r.Active=sb.AsOf<=a.Now && a.Now<sb.Expires && g.ValidFrom<=a.Now && a.Now<g.ValidUntil && (g.RevokedAt==nil || a.Now<*g.RevokedAt)
    r.Artifacts=len(ev.Artifacts)==3
    for _,k:=range []string{"agreement","receipt","output"} {
        v,ok:=ev.Artifacts[k]; raw,err:=base64.StdEncoding.Strict().DecodeString(v)
        if !ok || err!=nil || hash(raw)!=a.Context[k+"_digest"] {r.Artifacts=false}
    }
    if r.ClaimSignature && r.Context && (body["outcome"]=="ACCEPTED" || body["outcome"]=="REJECTED") {r.Outcome=body["outcome"]}
    return r
}

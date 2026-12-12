// Research-only envelope subtest, not full Arm A or a production verifier.
package main

import (
    "context"
    "crypto"
    "crypto/ed25519"
    "crypto/sha256"
    "encoding/hex"
    "encoding/json"
    "fmt"
    "os"
    "path/filepath"

    "github.com/secure-systems-lab/go-securesystemslib/dsse"
)

type verifier struct { key ed25519.PublicKey }
func (v verifier) Public() crypto.PublicKey { return v.key }
func (v verifier) KeyID() (string,error) { return "",nil }
func (v verifier) Verify(_ context.Context, data, sig []byte) error {
    if !ed25519.Verify(v.key,data,sig) { return fmt.Errorf("invalid signature") }
    return nil
}
type evidence struct {
    Envelope *dsse.Envelope `json:"envelope"`
    Snapshot json.RawMessage `json:"snapshot"`
    Policy json.RawMessage `json:"policy"`
    Artifacts map[string]string `json:"artifacts"`
}
type anchors struct {
    Transport string `json:"transport"`
    Root string `json:"root"`
    SnapshotPin string `json:"snapshot_pin"`
    PolicyPin string `json:"policy_pin"`
    Context map[string]string `json:"context"`
    Now int `json:"now"`
}
type corpus[T any] struct {
    Schema string `json:"schema"`
    Cases map[string]map[string]T `json:"cases"`
}
type row struct {
    ID string `json:"id"`
    Phase string `json:"phase"`
    Native string `json:"native_signature_verification"`
    Type string `json:"application_type_check"`
    Match bool `json:"match"`
    Error string `json:"native_error,omitempty"`
    Inner *innerFacts `json:"inner_facts,omitempty"`
    PayloadSHA string `json:"verified_payload_sha256,omitempty"`
}
func read[T any](path string, hashes map[string]string) T {
    var obj T
    raw,err:=os.ReadFile(path); if err!=nil { panic(err) }
    hashes[filepath.Base(path)]=fmt.Sprintf("%x",sha256.Sum256(raw))
    if err=json.Unmarshal(raw,&obj); err!=nil { panic(err) }
    return obj
}
func main(){
    if len(os.Args)!=2 { panic("usage: native-dsse shared-test") }
    hashes:=map[string]string{}
    p:=os.Args[1]
    e:=read[corpus[evidence]](filepath.Join(p,"evidence.json"),hashes)
    a:=read[corpus[anchors]](filepath.Join(p,"anchors.json"),hashes)
    if e.Schema!="sac-shared-evidence-test-v1" || a.Schema!="sac-shared-anchors-test-v1" || len(e.Cases)!=8 || len(a.Cases)!=8 { panic("corpus mismatch") }
    rows:=[]row{}
    all:=true
    for i:=1;i<=8;i++ {
        id:=fmt.Sprintf("STD-%03d",i)
        phases:=[]string{"current"}
        if i==5 || i==7 || i==8 { phases=[]string{"prior","current"} }
        if len(e.Cases[id])!=len(phases) || len(a.Cases[id])!=len(phases) { panic("phase count mismatch") }
        for _,phase:=range phases {
            ev,ok:=e.Cases[id][phase]; if !ok { panic("missing evidence") }
            anchor,ok:=a.Cases[id][phase]; if !ok { panic("missing anchor") }
            key,err:=hex.DecodeString(anchor.Transport)
            if err!=nil || len(key)!=ed25519.PublicKeySize { panic("invalid test key") }
            r:=row{ID:id,Phase:phase,Native:"NOT_APPLICABLE",Type:"NOT_EVALUATED"}
            if ev.Envelope!=nil {
                v,err:=dsse.NewEnvelopeVerifier(verifier{ed25519.PublicKey(key)})
                if err!=nil { panic(err) }
                _,body,err:=v.VerifyAndDecode(context.Background(),ev.Envelope)
                if err!=nil { r.Native="REJECTED"; r.Error=err.Error() } else {
                    r.Native="VERIFIED"
                    r.PayloadSHA=fmt.Sprintf("%x",sha256.Sum256(body))
                    r.Type="MISMATCH"
                    if ev.Envelope.PayloadType=="https://example.invalid/sac-lab/signed-claim/v1" {
                        r.Type="MATCH"
                        facts:=inner(ev,anchor,body)
                        r.Inner=&facts
                    }
                }
            }
            wantSig,wantType:="VERIFIED","MATCH"
            if i==2 { wantType="MISMATCH" }
            if i==3 { wantSig,wantType="REJECTED","NOT_EVALUATED" }
            if i==6 { wantSig,wantType="NOT_APPLICABLE","NOT_EVALUATED" }
            r.Match=r.Native==wantSig && r.Type==wantType
            if wantSig=="VERIFIED" && wantType=="MATCH" {
                f:=r.Inner
                r.Match=r.Match && f!=nil && f.SnapshotPin && f.RootSignature && f.PolicyPin && f.ClaimSignature && f.Context && f.Scope && f.Outcome=="ACCEPTED" && f.Artifacts==(i!=4) && f.Active==(!(i==7 && phase=="current"))
            } else {
                r.Match=r.Match && r.Inner==nil
            }
            all=all&&r.Match
            rows=append(rows,r)
        }
    }
    result:=map[string]any{"scope":"native DSSE plus independent Go inner checks on synthetic corpus; no end-to-end Arm A","library":"go-securesystemslib v0.11.0","input_sha256":hashes,"rows":rows,"full_comparison":"NOT_RUN","payment_authority":false,"settlement_execution":false}
    enc:=json.NewEncoder(os.Stdout);enc.SetIndent("","  ")
    if err:=enc.Encode(result);err!=nil { panic(err) }
    if !all { os.Exit(1) }
}

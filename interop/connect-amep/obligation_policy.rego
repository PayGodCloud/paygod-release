# Local trusted orchestration only. Never accept producer-supplied facts as verified.
package obligation_research
import rego.v1

reason := "CAPTURE_NOT_MATCHED" if {
    not input.capture_integrity == "MATCHED"
} else := "NATIVE_NOT_EVALUATED" if {
    not input.native_execution == "EVALUATED"
} else := "NATIVE_VIOLATED" if {
    input.native_amep.outcome == "violated"
} else := "NATIVE_UNRESOLVED" if {
    input.native_amep.outcome == "unresolved"
} else := "NATIVE_PRESERVED_ACCEPTANCE_UNKNOWN" if {
    input.native_amep.outcome == "preserved"
    input.acceptance == "UNKNOWN"
} else := "UNSUPPORTED_FACTS"

result := {
    "reason": reason,
    "progression": "WITHHOLD",
    "payment_authority": false,
    "settlement_execution": false
}

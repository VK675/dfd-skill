| # | Element | Kind | Zone | Data | STRIDE to consider | Threat (candidates: confirm or drop) | Mitigation | Owner / work item |
|---|---|---|---|---|---|---|---|---|
| 1 | Customer | entity | Internet (untrusted) | | S R |  | | |
| 2 | LLM provider | entity | AI vendor | | S R | LLM03 supply chain (model/provider); provider retention of prompts (zero-retention? DPA? region?); LLM02 PII sent to the provider - minimised? redacted?; LLM10 unbounded consumption (cost, rate limits) | | |
| 3 | Support staff | entity | Staff network | | S R |  | | |
| 4 | Answer customer (agent) | process | Support platform | | S T R I D E | LLM01 direct prompt injection from Customer; LLM01 indirect injection through retrieved/tool/model content; LLM02 sensitive data in prompts/outputs (PII); LLM05 improper output handling: model output used downstream unchecked; LLM07 system prompt leakage; LLM10 unbounded consumption (cost, rate limits); LLM09 misinformation reaching Customer; LLM06 excessive agency: writes/calls Change billing plan - least privilege? human approval? | | |
| 5 | Search help articles | process | Support platform | | S T R I D E |  | | |
| 6 | Change billing plan | process | Support platform | | S T R I D E |  | | |
| 7 | Publish help article | process | Support platform | | S T R I D E |  | | |
| 8 | Review audit trail | process | Support platform | | S T R I D E |  | | |
| 9 | KB Help articles | store | Support platform |  | T R I D | LLM08 vector/embedding weaknesses (access control per document, inversion) | | |
| 10 | BILL Billing accounts | store | Support platform |  | T R I D |  | | |
| 11 | LOG Audit log | store | Support platform |  | T R I D |  | | |
| 12 | Customer → Answer customer: Chat message [PII · HTTPS · session] | flow (crosses boundary) | Internet (untrusted) → Support platform | PII | T I D | T: untrusted input - validated where it enters Answer customer?; D: what if it stops or floods? | | |
| 13 | Answer customer → Customer: Answer [HTTPS] | flow (crosses boundary) | Support platform → Internet (untrusted) |  | T I D | T/S: can Customer tell a real 'Answer' from a forged one (commands, actuators, payments)?; D: what if it stops or floods? | | |
| 14 | Answer customer → LLM provider: Prompt [PII · HTTPS · API key] | flow (crosses boundary) | Support platform → AI vendor | PII | T I D | I: PII leaves to LLM provider - needed? minimised?; D: what if it stops or floods? | | |
| 15 | LLM provider → Answer customer: Completion [HTTPS] | flow (crosses boundary) | AI vendor → Support platform |  | T I D | S: anyone can pretend to be LLM provider (no auth noted); T: untrusted input - validated where it enters Answer customer?; D: what if it stops or floods? | | |
| 16 | Support staff → Publish help article: Article [HTTPS · SSO] | flow (crosses boundary) | Staff network → Support platform |  | T I D | T: untrusted input - validated where it enters Publish help article?; D: what if it stops or floods? | | |
| 17 | Review audit trail → Support staff: Audit trail [HTTPS · SSO] | flow (crosses boundary) | Support platform → Staff network |  | T I D | D: what if it stops or floods? | | |

Taint paths to agent Answer customer, which sends 'Plan change request' to Change billing plan (LLM01 + LLM06 together):
- Customer → Chat message
- LLM provider → Completion
- Support staff → Article → Published article → Matching articles → Retrieved context
Add validation or human approval on the way (mark the flow "validated" / "human_approval") or narrow the agent's permissions.

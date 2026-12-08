# PROF and Complete Signal Classification Set

## PROF (Probe / Rule / Outcome / Fact)
The four allowed human moves in the collaborative / inverted style.  
A Probe must not contain the answer.  
The human informs until the agent owns a viable approach; the agent updates the system of record.

## Complete classification set

### Group-discriminating
1. Solution-shape supplied  
2. Non-leaking Probe  
3. Fact added  
4. Rule stated (binding constraint)  
5. Gap surfaced then filled  
6. Pre-empted gap  
7. Reuse or engagement with prior record (explicit or indirect)  
8. Agent-internal reflection or episodic store requested/accepted  

### Universally useful
9. Testable definition of done / success criteria  
10. Explicit uncertainty or confidence marked by the human  
11. Decomposition into ordered sub-questions or stages  
12. Negative examples or counter-cases supplied  
13. Positive examples or worked fragments supplied  
14. Request for the agent to surface its own assumptions  
15. Rationale captured (why written into a durable place)  
16. Scope or constraint boundary explicitly limited  
17. Tool or action authorization  
18. Format or schema constraint  
19. Role or persona assignment  
20. Iteration or refinement directive  
21. Explicit hand-off or termination condition  
22. Correction of the agent’s prior misunderstanding  
23. Meta-request about process  

Counts are kept per signal. Multiple signals and multiple occurrences per turn are allowed.  
Group membership is read from the discriminating layer; quality inside any group is read from the universal layer.  
Indirect references to ADRs or knowledge domains count as signal 7.

Executable rules: `docs/signal-decision-rules.md` and `tools/signals.py`. A count above zero requires an excerpt. Uncertain flags do not increment counts.

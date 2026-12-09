# Fit model promoted from shadow mode to live ordering

- **Project:** AutoScout
- **When:** Nov 2026
- **What happened:** Built an LLM editorial-fit rubric (Jev) and ran it in shadow mode for 14 production runs against the editor's real decisions. Within-run AUC rose from 0.61 to 0.75 and Recall@40% by 22 points, so it now orders the review list.
- **Proof:** https://blog.dmdz.dev/posts/autoscout-scoring/
- **Skills shown:** LLM evals, shadow-mode rollout, ranking metrics

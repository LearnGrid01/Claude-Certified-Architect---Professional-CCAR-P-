# Claude-Certified-Architect---Professional-CCAR-P-
Claude Certified Architect - Professional (CCAR-P) Exam 

**CCAR-P Exam Guide: Companion Labs**

Five hands-on labs for Appendix G of the book. Every lab runs offline in MOCK mode (no API key, no network) so you can verify your setup and the logic first, then run against the real Claude API.



**Requirements:** 


Python 3.11+.  
For real mode: pip install anthropic and export ANTHROPIC_API_KEY=... 
Lab 4 also needs: pip install "mcp[cli]".


Model names are read from environment variables (never hard-code them): export ANTHROPIC_MODEL=claude-sonnet-5-5      # generator / agent model (verify the current name) export JUDGE_MODEL=claude-haiku-5-5           # grader model (a different model from the generator)


Cost safety: create a dedicated workspace with a monthly spend limit before real-mode runs. Run the tests first:  python lab3_agent/test_agent.py ; python lab4_mcp/test_tools.py ; python lab5_rag/canary_test.py


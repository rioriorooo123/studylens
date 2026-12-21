# Custom local glossary

Use a UTF-8 JSON object mapping nonblank scientific terms to nonblank string definitions.
Copy examples/glossary.json and edit your copy. Terms are trimmed and case-folded;
definitions are trimmed. Duplicate normalized keys within the same file are rejected.
Custom entries override matching built-in terms; all other built-ins remain available.
Invalid files stop analysis with an error. Omitting the file preserves default behavior.

From the repository root:

    python -m studylens.cli examples/sample-paper.txt --glossary examples/glossary.json

For the optional local Streamlit interface, select the JSON file in the glossary uploader.
The glossary feature uses only Python's standard library and does not access the network.
Custom definitions are user-generated, not scientifically verified; check authoritative
sources before relying on them. Matching retains the existing keyword-based limitations.

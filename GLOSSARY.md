# RAGOps Box

Terms for a system that answers questions about Thai law from a fixed set of PDFs, cites the page behind each answer, and blocks changes that make the answers worse.

## Language

### People

**Owner**:
The person who runs RAGOps Box and is the only one who adds a **Document**.
_Avoid_: Admin, user

**Visitor**:
Anyone who asks a question, without an account.
_Avoid_: User, customer, member

**Visitor Key**:
An LLM provider key that belongs to a **Visitor** and pays for the answers written for them.
_Avoid_: Our key, app key, token

### Documents

**Corpus**:
The full set of **Documents** that every **Visitor** asks questions against.
_Avoid_: Knowledge base, library, dataset

**Document**:
One PDF file in the **Corpus**. A law appears only as the consolidated text in force today, never as an older version.
_Avoid_: File, source, law

**Translation**:
A **Document** that is the English version of a Thai one and matches the text in force. When both cover a question, a **Page** from either counts as correct.
_Avoid_: English document

**Page**:
A position inside a **Document**'s PDF file, counted from 1. The number printed on the paper can differ and is never used.
_Avoid_: Printed page number, Royal Gazette page

**Passage**:
The unit that search returns: one numbered section (มาตรา or ข้อ) of a **Document**, or part of one when the section is long. It can run across two **Pages**.
_Avoid_: Chunk, snippet, paragraph

### Answers

**Citation**:
The **Document** and the **Page**, or run of **Pages**, that support a statement in an answer.
_Avoid_: Reference, source, link

**Not Found**:
The answer given when the **Corpus** does not cover the question. It shows the closest **Pages** and never falls back on what the model knows.
_Avoid_: Refusal, error, no result

**Search Only**:
What a **Visitor** gets on our own site without a **Visitor Key**: matching **Passages** and their **Pages**, with no written answer.
_Avoid_: Demo mode, free mode, fallback

**Connected App**:
A **Visitor**'s own AI app that searches the **Corpus** and writes the answer itself, on the subscription they already pay for. We measure the search behind it, not the answer.
_Avoid_: CLI, plugin, integration

**Sample Answer**:
An answer written ahead of time and shown to a **Visitor** as an example.
_Avoid_: Cached answer, demo answer

### Quality

**Qualified Model**:
An LLM that has passed the **Golden Dataset** and that a **Visitor** may therefore choose.
_Avoid_: Supported model, recommended model

**Golden Dataset**:
The questions used to measure quality, each with an answer and **Pages** the **Owner** has approved.
_Avoid_: Test set, benchmark, corpus

**Tuning Set**:
The part of the **Golden Dataset** used while improving the system and by the **Eval Gate**.
_Avoid_: Training set, dev set

**Held-out Set**:
The part of the **Golden Dataset** kept aside and run only at the end of a phase, to show whether gains hold on unseen questions.
_Avoid_: Test set, validation set

**Judge**:
The one fixed LLM that decides whether an answer is supported by its **Citations**. Its verdicts are compared with the **Owner**'s own on a sample before they are trusted.
_Avoid_: Evaluator, grader

**Baseline**:
The scores of the current `main` branch, which every change is compared with.
_Avoid_: Target, threshold

**Eval Gate**:
The check that blocks a change from merging when its scores on the **Tuning Set** are worse than the **Baseline** by more than the allowed margin.
_Avoid_: Tests, CI

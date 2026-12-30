# Document Validation Checker

A small web application that checks a Word document against rules written in plain English.

You upload a `.docx` file and write your rules, one per line. The application shows, for
every rule, which text violates it, where that text is in the document, and a short
explanation of why it was chosen.

**Example.** For the rule

> The document must not contain any number that reveals the performance of the system.

a sentence such as "The maximum detection range is 50 km" is reported as a violation.

The same check is also available as an [Agent Skill](#agent-skill) for agents such as Claude
Code. It does not need an OpenAI key.

## Installation

You need Python 3.12 and an [OpenAI API key](https://platform.openai.com/api-keys).

**Windows (PowerShell)**

```powershell
git clone https://github.com/anvaavraham/docx-rule-checker.git
cd docx-rule-checker
py -3.12 -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
copy .env.example .env
```

**macOS or Linux**

```bash
git clone https://github.com/anvaavraham/docx-rule-checker.git
cd docx-rule-checker
python3.12 -m venv venv
venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
```

Then open the new `.env` file and add your key:

```
OPENAI_API_KEY=your-key
```

`GOOGLE_API_KEY` is optional. If it is set, a Google model is used as a backup when a call
to OpenAI fails. The `.env` file is ignored by git, so your keys stay on your computer.

## Running

Windows:

```powershell
venv\Scripts\python.exe -m streamlit run app.py
```

macOS or Linux:

```bash
venv/bin/python -m streamlit run app.py
```

The page opens at http://localhost:8501.

1. Upload a Word document. There are four demo documents in the `samples` folder.
2. Write your rules in English, one per line.
3. Press **Start testing**. A clock shows that the test is running. In our tests, a demo
   document took about 20 seconds.

To correct a rule, edit it and press **Start testing** again. To check another document with
the same rules, upload it instead of the current one. **Start over with a new document**
clears everything.

### Rules to try

```
The document must not contain any number that reveals the performance of the system.
The document must not mention cameras.
The document must not contain email addresses or phone numbers.
The document must include a chapter about safety.
The document must include a chapter about environmental protection.
The document should be good.
```

The wording of a rule matters. A broad rule gives many results, and some of them may be
borderline. A precise rule, such as "must not contain measured values with a unit", gives
fewer. The last rule above, "The document should be good.", is an example of an unclear rule: it
does not say what to look for, so it is reported as "Not tested".

## How it works

```
.docx file -> check the file -> extract text blocks --+
                                                      +-> AI model -> check quotes -> results
rules ------> check that they are in English ---------+
```

1. **Extraction.** The document is read as blocks: paragraphs, table rows and text boxes. A
   block is never split, so a sentence inside it is never cut. Every block keeps its location.
2. **Language check.** Rules in other alphabets are rejected locally. The model then names the
   language of the remaining rules, to find languages such as French.
3. **Checking.** All the rules are sent together with the text, and each one is judged
   separately. A document of up to 20,000 words (about 50 pages) is sent whole. A longer one is
   sent in chunks of up to 1,200 words, each with its neighbouring blocks as context.
4. **Verification.** Every reported text is compared with the document. If it is not found
   where the model said, it is shown with a warning and not hidden.
5. **Failures.** If any call to the model fails, no results are shown and the user is asked to
   try again, so partial results never look like a complete check.

| File | Purpose |
|---|---|
| `app.py` | The web page (Streamlit) |
| `checker/extractor.py` | Reads the text of the Word document |
| `checker/validation.py` | Checks the file type and the language of the rules |
| `checker/rules.py` | Gives every rule an id |
| `checker/chunker.py` | Splits long documents |
| `checker/analyzer.py` | The instructions for the model, and the check itself |
| `checker/llm.py` | The models: `gpt-6.2-sol`, with `gemini-3.5-flash-lite` as a backup |
| `skills/docx-rule-checker/` | The same check as an Agent Skill |
| `samples/` | Four fictional demo documents, and the scripts that build them |

## Agent Skill

The folder `skills/docx-rule-checker` holds the same check as an Agent Skill. The agent does
the checking itself, so no OpenAI key is needed. The skill needs Python with `python-docx`.

To use it in Claude Code, copy the folder into `.claude/skills` in your project, or into
`~/.claude/skills` to have it in every project. From the folder of this repository, in
PowerShell:

```powershell
New-Item -ItemType Directory -Force .claude\skills
Copy-Item -Recurse skills\docx-rule-checker .claude\skills\
```

On macOS or Linux:

```bash
mkdir -p .claude/skills
cp -r skills/docx-rule-checker .claude/skills/
```

Then start a **new** Claude Code session in this folder, because skills are loaded when a
session starts, and ask:

```
Use the docx-rule-checker skill. Check samples/water_purifier.docx against this rule: The document must not contain percentages.
```

Three violations should be found: "85 %", "40 %" and "99.99 percent".

Other agents that support the `SKILL.md` format can load the same folder.

## What is checked

| Checked | Not checked |
|---|---|
| Paragraphs and headings | Pictures, including text inside them |
| Lists | Headers and footers |
| Tables | Footnotes and endnotes |
| Text boxes, and shapes with text such as flowcharts | Text added with Track Changes that was not accepted yet |

A document without any text, such as an empty one or one with only a picture, is not
processed, and a message explains why.

## Limitations

- The results come from an AI model. It can miss a violation or report a borderline one, and
  two runs may differ slightly. Important documents should also be reviewed by a person.
- We chose 20,000 words as the largest document that is sent to the model whole. In longer
  documents, rules about the whole document, such as "must include a chapter about safety", are
  reported as "Not tested". To raise this limit, change `WHOLE_DOCUMENT_MAX_WORDS` at the top of
  `checker/analyzer.py`. The model accepts longer texts, but may miss more details in them.
- Tables with merged cells, or tables inside tables, may be read only partly.
- Documents are expected to be in English. Only the language of the rules is checked.
- One document is checked at a time.

## Privacy

The text of the document and the rules are sent to OpenAI, or to Google if the backup is used.
Do not upload documents that may not be shared with these services.

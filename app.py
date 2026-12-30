"""Browser interface. Run: venv\\Scripts\\python.exe -m streamlit run app.py"""

import re
import time
from concurrent.futures import ThreadPoolExecutor
from html import escape

import streamlit as st

from checker import llm
from checker.analyzer import ChunkReport, analyze
from checker.rules import make_rules
from checker.validation import (
    InputError,
    LanguageReport,
    check_language,
    check_script,
    read_docx,
)

RULES_EXAMPLE = """\
Example:
The document must not contain any number that reveals the performance of the system.
The document must not contain email addresses or phone numbers."""

# The example must not look like text that the user has already written.
STYLE = """<style>
textarea::placeholder {
    color: #a9b4c0 !important;
    -webkit-text-fill-color: #a9b4c0 !important;
    font-style: italic;
}
.why {
    color: #5f6b78;
    font-size: 0.75rem;
}
</style>"""


def run_check(blocks, rules):
    """Check the language of the rules, and then the document.

    Runs in a background thread, so that the page can show the elapsed time.

    Args:
        blocks: The blocks of the document.
        rules: The Rule objects to check.

    Returns:
        A Result object.
    """
    check_language(rules, llm.structured_model(LanguageReport))
    return analyze(blocks, rules, llm.structured_model(ChunkReport))


def start_testing():
    """Validate the input and start the check in the background.

    Called when the user presses the button. Takes the input from the session state and
    stores there either the running job or an error message.
    """
    state = st.session_state
    file = state[f"file_{state.upload_number}"]
    state.error = state.report = None
    try:
        if file is None:
            raise InputError("Please upload a Word document (.docx) first.")
        rules = make_rules(state.rules_text.splitlines())
        if not rules:
            raise InputError("Please write at least one rule.")
        check_script(rules)
        blocks = read_docx(file, file.name)
    except InputError as error:
        state.error = str(error)
        return
    executor = ThreadPoolExecutor(max_workers=1)
    state.job = {
        "future": executor.submit(run_check, blocks, rules),
        "started": time.monotonic(),
        "rules": rules,
        "file_name": file.name,
    }
    executor.shutdown(wait=False)


def start_over():
    """Clear the document, the rules and the results from the session state."""
    state = st.session_state
    state.error = state.report = None
    state.rules_text = ""
    state.upload_number += 1  # A new key gives an empty upload box.


def wait_for_job(job, clock):
    """Show a running clock until the check ends, then store its outcome.

    Args:
        job: The running job that start_testing created.
        clock: The place on the page where the clock is shown.
    """
    while not job["future"].done():
        seconds = int(time.monotonic() - job["started"])
        clock.info(
            f"Testing the document... {seconds // 60:02}:{seconds % 60:02} elapsed. "
            "Please keep this page open.",
            icon="⏳",
        )
        time.sleep(0.5)

    state = st.session_state
    try:
        state.report = {
            "result": job["future"].result(),
            "rules": job["rules"],
            "file_name": job["file_name"],
            "seconds": round(time.monotonic() - job["started"]),
        }
    except InputError as error:
        state.error = str(error)
    except Exception as error:  # Only the type: messages may include request details.
        state.error = (
            "The test could not be completed, so no results are shown "
            f"({type(error).__name__}). "
            "Check the API keys and the internet connection, and try again."
        )
    state.job = None
    st.rerun()


def highlight(text, quote):
    """Mark a quote inside a text.

    Args:
        text: The full text of the paragraph or table row.
        quote: The part to mark.

    Returns:
        Safe HTML. If the quote is not found, nothing is marked.
    """
    pattern = r"\s+".join(map(re.escape, quote.split()))
    match = re.search(pattern, text, re.IGNORECASE) if pattern else None
    if not match:
        return escape(text)
    start, end = match.span()
    return (
        f"{escape(text[:start])}<mark>{escape(text[start:end])}</mark>"
        f"{escape(text[end:])}"
    )


def show_violation(violation):
    """Show one violation: its location, its text and the explanation.

    Args:
        violation: The Violation object to show.
    """
    with st.container(border=True):
        if violation.block_text:
            st.html(
                f"<small>{escape(violation.location)}</small>"
                f"<p>{highlight(violation.block_text, violation.text)}</p>"
            )
        else:  # Something is missing from the document, so there is no text to mark.
            st.text(violation.text)
        if not violation.verified:
            st.warning(
                "Unclear: the model reported this text, but it was not found there. "
                "Please check it yourself."
            )
            if violation.block_text:
                st.text(violation.text)
        if violation.why:
            st.html(f'<div class="why">Why: {escape(violation.why)}</div>')


def show_report(report):
    """Show the results of a check, rule by rule.

    Args:
        report: A dictionary with the result, the rules, the file name and the time.
    """
    result = report["result"]
    st.header("Results")
    st.text(f"{report['file_name']} - finished in {report['seconds']} seconds")
    st.info(
        "To change a rule, edit it in the box above and press Start testing again. "
        "The document and the other rules stay as they are."
    )

    for rule in report["rules"]:
        violations = [v for v in result.violations if v.rule.id == rule.id]
        st.html(f"<h3>Rule {rule.id.removeprefix('R')}</h3><p>{escape(rule.text)}</p>")
        if violations:
            st.error(f"Violations found: {len(violations)}")
        if rule in result.untested_rules:
            st.warning(result.untested_reason)
        elif not violations:
            st.success("No violations found.")
        for violation in violations:
            show_violation(violation)


def main():
    """Build the page: the introduction, the input fields and the results."""
    st.set_page_config(page_title="Document Validation Checker", page_icon="📄")
    state = st.session_state
    for key in ("job", "error", "report"):
        state.setdefault(key, None)
    state.setdefault("upload_number", 0)
    running = state.job is not None

    st.html(STYLE)
    st.title("Welcome to the Document Validation Checker")
    st.write(
        "This system checks whether a document violates rules that you define. Upload a "
        "Word document, write your rules, and the system will show you what violates "
        "each rule and where it was found."
    )
    st.write(
        "To check another document with the same rules, simply upload it instead of the "
        "current one. To begin again with new rules too, press **Start over with a new "
        "document**."
    )
    st.caption("Below each result, the AI model briefly explains why it was chosen.")

    file = st.file_uploader(
        "1. Upload a Word document (.docx only)",
        type=["docx"],
        key=f"file_{state.upload_number}",
    )
    if file is not None:
        try:
            read_docx(file, file.name)
            st.success("The file is a valid Word document.")
        except InputError as error:
            st.error(str(error))

    st.text_area(
        "2. Write your rules, one rule per line (English only)",
        key="rules_text",
        placeholder=RULES_EXAMPLE,
        height=160,
    )
    # Only the button is locked during a test. Locking the rules box in the same moment
    # that its new text is sent makes the browser show the previous text. Editing is
    # safe, because the running test keeps its own copy of the rules and the document.
    with st.container(horizontal=True):
        st.button(
            "Start testing",
            type="primary",
            on_click=start_testing,
            disabled=running,
        )
        st.button("Start over with a new document", on_click=start_over, disabled=running)
    st.caption("The text of the document and the rules are sent to an external AI model.")

    # One place for the clock, the error and the results, so that each replaces the last.
    output = st.empty()
    if running:
        wait_for_job(state.job, output)
    elif state.error:
        output.error(state.error)
    elif state.report:
        with output.container():
            show_report(state.report)


main()

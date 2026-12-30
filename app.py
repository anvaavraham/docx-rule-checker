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
The document must not contain any number that reveals the performance of the system.
The document must not contain email addresses or phone numbers."""


def run_check(blocks, rules):
    """Runs in a background thread, so that the page can show the elapsed time."""
    check_language(rules, llm.structured_model(LanguageReport))
    return analyze(blocks, rules, llm.structured_model(ChunkReport))


def start_testing():
    """Validate the input and start the check in the background."""
    state = st.session_state
    state.error = state.report = None
    try:
        if state.file is None:
            raise InputError("Please upload a Word document (.docx) first.")
        rules = make_rules(state.rules_text.splitlines())
        if not rules:
            raise InputError("Please write at least one rule.")
        check_script(rules)
        blocks = read_docx(state.file, state.file.name)
    except InputError as error:
        state.error = str(error)
        return
    executor = ThreadPoolExecutor(max_workers=1)
    state.job = {
        "future": executor.submit(run_check, blocks, rules),
        "started": time.monotonic(),
        "rules": rules,
        "file_name": state.file.name,
    }
    executor.shutdown(wait=False)


def wait_for_job(job, clock):
    """Show a running clock until the check ends, then store its outcome."""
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
    """Return the block as safe HTML, with the quote marked."""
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


def show_report(report):
    result = report["result"]
    st.header("Results")
    st.text(f"{report['file_name']} - finished in {report['seconds']} seconds")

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
    st.set_page_config(page_title="Document Rule Checker", page_icon="📄")
    state = st.session_state
    for key in ("job", "error", "report"):
        state.setdefault(key, None)
    running = state.job is not None

    st.title("Hello! 👋")
    st.write("Upload a document, write your rules, and see where the document breaks them.")

    st.file_uploader(
        "1. Upload a Word document (.docx only)",
        type=["docx"],
        key="file",
    )
    if state.file is not None:
        try:
            read_docx(state.file, state.file.name)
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
    st.button("Start testing", type="primary", on_click=start_testing, disabled=running)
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

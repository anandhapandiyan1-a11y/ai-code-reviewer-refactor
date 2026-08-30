import argparse
import sys
import os
import json
from pathlib import Path

# Fix module import path so 'src' package is recognized correctly
current_dir = Path(__file__).resolve().parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

from src.validator import validate_env
from src.reviewer import CodeReviewer
from src.logger import log_success, log_error, log_warning, log_info, log_highlight, log_step

def generate_html_report(review_result: dict, filename: str) -> str:
    """Generate a clean, styled HTML report from review results."""
    summary = review_result.get('summary', 'N/A')
    issues = review_result.get("issues", [])
    strengths = review_result.get("strengths", [])
    suggestions = review_result.get("suggestions", [])

    issues_html = ""
    if issues:
        for issue in issues:
            severity = issue.get("severity", "info").upper()
            line = issue.get("line", "?")
            desc = issue.get("description", "No description")
            suggestion = issue.get("suggestion", "No suggestion provided")
            
            badge_color = "#e74c3c" if severity == "ERROR" else ("#f39c12" if severity == "WARNING" else "#3498db")
            
            issues_html += f"""
            <div style="border-left: 4px solid {badge_color}; background: #f9f9f9; padding: 12px; margin-bottom: 10px; border-radius: 4px;">
                <strong><span style="color: {badge_color};">{severity}</span> Line {line}</strong>
                <p style="margin: 5px 0;">{desc}</p>
                <div style="font-size: 0.9em; color: #555;"><strong>Suggestion:</strong> {suggestion}</div>
            </div>
            """
    else:
        issues_html = "<p style='color: #27ae60;'>No issues found! Code looks great.</p>"

    strengths_html = "".join([f"<li>{s}</li>" for s in strengths]) if strengths else "<li>None listed</li>"
    suggestions_html = "".join([f"<li>{s}</li>" for s in suggestions]) if suggestions else "<li>None listed</li>"

    html_content = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <title>Code Review Report - {filename}</title>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; margin: 0; padding: 20px; background: #f4f6f9; color: #333; }}
            .container {{ max-width: 800px; margin: auto; background: #fff; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }}
            h1 {{ color: #2c3e50; border-bottom: 2px solid #eaeaea; padding-bottom: 10px; }}
            h2 {{ color: #34495e; margin-top: 20px; }}
            .summary {{ background: #e8f4fd; padding: 15px; border-left: 4px solid #3498db; border-radius: 4px; }}
            ul {{ padding-left: 20px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>Code Review Report</h1>
            <p><strong>File:</strong> {filename}</p>
            
            <h2>Summary</h2>
            <div class="summary">{summary}</div>
            
            <h2>Issues Found</h2>
            {issues_html}
            
            <h2>Strengths</h2>
            <ul>{strengths_html}</ul>
            
            <h2>General Suggestions</h2>
            <ul>{suggestions_html}</ul>
        </div>
    </body>
    </html>
    """
    return html_content

def main() -> None:
    """Main CLI entry point for AI Code Review tool."""
    # Phase 1: Environment validation
    api_key = validate_env()

    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description="AI-Powered Code Review Tool using Google Gemini API"
    )
    parser.add_argument(
        "filepath",
        type=str,
        help="Path to the Python file to review"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="gemini-3.6-flash",
        help="Gemini model to use (default: gemini-3.6-flash)"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Output file path (supports .json or .html)"
    )
    args = parser.parse_args()

    # Phase 2: File validation
    file_path = Path(args.filepath)

    if not file_path.exists():
        log_error(f"File not found: {args.filepath}")
        sys.exit(1)

    if not file_path.suffix == ".py":
        log_warning(f"File is not a Python file: {args.filepath}")
        log_info("Review will proceed anyway, but results may be less accurate")

    # Read the file content with robust exception handling
    try:
        code_content = file_path.read_text(encoding="utf-8")
    except FileNotFoundError:
        log_error(f"File not found: {args.filepath}")
        sys.exit(1)
    except UnicodeDecodeError:
        log_error(f"Encoding error reading {args.filepath}. Try checking file encoding.")
        sys.exit(1)
    except PermissionError:
        log_error(f"Permission denied reading: {args.filepath}")
        sys.exit(1)
    except Exception as e:
        log_error(f"Failed to read file: {str(e)}")
        sys.exit(1)

    # Phase 3: Initialize reviewer and analyze
    log_step(f"Starting code review: {file_path.name}")

    try:
        reviewer = CodeReviewer(model=args.model)
    except ValueError as e:
        log_error(str(e))
        sys.exit(1)

    # Phase 4: Perform the review
    review_result = reviewer.review_code(code_content, file_path.name)

    # Phase 5: Display results
    print("\n" + "="*60)
    print(f"  CODE REVIEW REPORT: {file_path.name}")
    print("="*60 + "\n")

    # Summary
    log_info(f"Summary: {review_result.get('summary', 'N/A')}")

    # Issues
    issues = review_result.get("issues", [])
    if issues:
        print(f"\nIssues Found: {len(issues)}\n")
        for issue in issues:
            severity = issue.get("severity", "info").upper()
            line = issue.get("line", "?")
            desc = issue.get("description", "No description")
            suggestion = issue.get("suggestion", "No suggestion provided")

            if severity == "ERROR":
                print(f"  ERROR Line {line}: {desc}")
            elif severity == "WARNING":
                print(f"  WARN Line {line}: {desc}")
            else:
                print(f"  INFO Line {line}: {desc}")

            if suggestion:
                print(f"      -> Suggestion: {suggestion}")
            print()
    else:
        log_success("No issues found! Code looks good.")

    # Strengths
    strengths = review_result.get("strengths", [])
    if strengths:
        print(f"Strengths:")
        for strength in strengths:
            print(f"  ✓ {strength}")

    # Suggestions
    suggestions = review_result.get("suggestions", [])
    if suggestions:
        print(f"\nGeneral Suggestions:")
        for suggestion in suggestions:
            print(f"  -> {suggestion}")

    print("\n" + "="*60)

    # Export to JSON or HTML if requested
    if args.output:
        try:
            output_path = Path(args.output)
            if output_path.suffix.lower() == '.html':
                html_data = generate_html_report(review_result, file_path.name)
                output_path.write_text(html_data, encoding='utf-8')
                log_success(f"HTML Report exported to: {args.output}")
            else:
                with open(args.output, 'w', encoding='utf-8') as f:
                    json.dump(review_result, f, indent=2, ensure_ascii=False)
                log_success(f"JSON Report exported to: {args.output}")
        except Exception as e:
            log_error(f"Failed to export report: {str(e)}")


if __name__ == "__main__":
    main()
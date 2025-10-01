#region generated meta
import typing
class Inputs(typing.TypedDict):
    markdown_content: str
    extensions: str | None
    output_format: typing.Literal["html5", "xhtml", "html4"] | None
class Outputs(typing.TypedDict):
    html_content: typing.NotRequired[str]
    output_file: typing.NotRequired[str]
#endregion

from oocana import Context
import markdown
import os

def main(params: Inputs, context: Context) -> Outputs:
    """
    Convert markdown content to HTML format with configurable extensions.

    Args:
        params: Input parameters including markdown content and options
        context: OOMOL context object for file operations and preview

    Returns:
        Dictionary containing the converted HTML content and output file path
    """
    try:
        # Get markdown content - support both direct text and file input
        markdown_content = params["markdown_content"]

        # If it looks like a file path, read the file
        if markdown_content and (markdown_content.endswith('.md') or
                                markdown_content.endswith('.markdown') or
                                markdown_content.endswith('.txt')):
            if os.path.exists(markdown_content):
                with open(markdown_content, 'r', encoding='utf-8') as f:
                    markdown_content = f.read()
            else:
                raise ValueError(f"Markdown file not found: {markdown_content}")

        if not markdown_content:
            raise ValueError("No markdown content provided")

        # Configure extensions
        extensions = params.get("extensions", [])
        if extensions is None:
            extensions = ["tables", "fenced_code", "codehilite"]

        # Configure output format
        output_format = params.get("output_format", "html5")

        # Extension configuration
        extension_configs = {}
        if "codehilite" in extensions:
            extension_configs["codehilite"] = {
                "css_class": "highlight",
                "use_pygments": True
            }

        # Create markdown instance with extensions
        md = markdown.Markdown(
            extensions=extensions,
            extension_configs=extension_configs,
            output_format=output_format
        )

        # Convert markdown to HTML
        html_content = md.convert(markdown_content)

        # Wrap in basic HTML structure if it's a full document
        if not html_content.strip().startswith('<html'):
            html_template = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Converted from Markdown</title>
    <style>
        body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; }}
        code {{ background-color: #f4f4f4; padding: 2px 4px; border-radius: 3px; }}
        pre {{ background-color: #f8f8f8; padding: 16px; border-radius: 6px; overflow-x: auto; }}
        blockquote {{ border-left: 4px solid #ddd; margin: 0; padding-left: 16px; color: #666; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #f2f2f2; }}
    </style>
</head>
<body>
{html_content}
</body>
</html>"""
            html_content = html_template

        # Save to storage directory if specified
        output_file_path = "/oomol-driver/oomol-storage/converted.html"
        os.makedirs(os.path.dirname(output_file_path), exist_ok=True)

        with open(output_file_path, 'w', encoding='utf-8') as f:
            f.write(html_content)

        # Preview the HTML content
        context.preview({
            "type": "html",
            "data": html_content
        })

        return {
            "html_content": html_content,
            "output_file": output_file_path
        }

    except Exception as e:
        raise ValueError(f"Failed to convert markdown to HTML: {str(e)}")
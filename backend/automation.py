from jinja2 import Environment, FileSystemLoader
from pathlib import Path
import json
import re
from llm_generation import generate_content

BASE_DIR = Path(__file__).parent


def _sanitize_filename(filename: str) -> str:
    sanitized = re.sub(r'[<>:"/\\|?*]', '_', filename)
    return sanitized.replace('–', '_').replace('—', '_')


def _sanitize_json_escapes(text: str) -> str:
    return re.sub(r'\\(?!["\\/bfnrtu])', r'\\\\', text)


def automation(position_description, llm_provider, language):
    json_schema = {
        "type": "object",
        "properties": {
            "company_name": {"type": "string"},
            "position_title": {"type": "string"},
            "greeting": {"type": "string"},
            "creative_hook": {"type": "string"},
            "most_relevant_experience": {"type": "string"},
            "why_this_firm_internship": {"type": "string"},
            "employer_address": {
                "type": "object",
                "properties": {
                    "street": {"type": "string"},
                    "house_number": {"type": "string"},
                    "city": {"type": "string"},
                    "postal_code": {"type": "string"},
                },
                "required": ["street", "house_number", "city", "postal_code"],
            },
        },
        "required": [
            "company_name", "position_title", "greeting",
            "creative_hook", "most_relevant_experience",
            "why_this_firm_internship", "employer_address",
        ],
    }

    cv_path = BASE_DIR / "cv.txt"
    with open(cv_path, "r", encoding="utf-8") as f:
        cv = f.read()

    user_prompt = position_description + "\n\n# CV:\n\n" + cv

    if language == "english":
        prompt_file = BASE_DIR / "prompts" / "system_prompt_en.txt"
        template_name = "template_en.tex"
    elif language == "german":
        prompt_file = BASE_DIR / "prompts" / "system_prompt_de.txt"
        template_name = "template_de.tex"
    else:
        raise ValueError(f"Unsupported language: '{language}'")

    with open(prompt_file, "r", encoding="utf-8") as f:
        system_prompt = f.read()

    env = Environment(loader=FileSystemLoader(str(BASE_DIR / "templates")))
    template = env.get_template(template_name)

    system_prompt += f"\n\n{json.dumps(json_schema)}"

    text = generate_content(llm_provider, system_prompt, user_prompt)

    if '```json' in text:
        text = text.split('```json')[1].split('```')[0].strip()
    elif '```' in text:
        text = text.split('```')[1].split('```')[0].strip()

    sanitized = _sanitize_json_escapes(text)
    data = json.loads(sanitized)

    output_json = BASE_DIR / "outputs" / "last_output.json"
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    rendered_tex = template.render(
        company_name=data.get('company_name'),
        position_title=data.get('position_title'),
        greeting=data.get('greeting'),
        creative_hook=data.get('creative_hook'),
        most_relevant_experience=data.get('most_relevant_experience'),
        why_this_firm_internship=data.get('why_this_firm_internship'),
        employer_address=data.get('employer_address', {}),
        street=data.get('employer_address', {}).get('street'),
        house_number=data.get('employer_address', {}).get('house_number'),
        city=data.get('employer_address', {}).get('city'),
        postal_code=data.get('employer_address', {}).get('postal_code'),
    )

    company = data.get('company_name', 'company')
    title = data.get('position_title', 'position')
    filename = _sanitize_filename(f"{company}_{title}").replace(' ', '_')
    output_path = BASE_DIR / "outputs" / f"{filename}_cover_letter.tex"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(rendered_tex)

    print(f"Cover letter saved to: {output_path}")

"""Build the English and Simplified Chinese GitHub Pages editions."""

import argparse
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import struct
from string import Template
from urllib.parse import urljoin
from xml.sax.saxutils import escape as xml_escape


ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / "content"
LAYOUT = Template((CONTENT / "layout.html").read_text(encoding="utf-8"))
HOME = Template((CONTENT / "home.html").read_text(encoding="utf-8"))
CONFIG = json.loads((ROOT / "site-config.js").read_text(encoding="utf-8").split("=", 1)[1].strip().rstrip(";"))
BASE = CONFIG["publicBaseUrl"]
GITHUB = "https://github.com/GuanyuZooou/"
ZH_DIR = "zh-cn/"
LEGACY_DIAGRAMS = ("fem-workflow.svg", "ml-workflow.svg", "imaging-workflow.svg", "ai-workflow.svg")
DOCTORAL_CASES = (("fem", "fem"), ("ml", "ml"), ("imaging", "imaging"))


def read_json(name):
    return json.loads((CONTENT / name).read_text(encoding="utf-8"))


def esc(value):
    return html.escape(value, quote=True)


def link(label, url, css=""):
    cls = f' class="{esc(css)}"' if css else ""
    return f'<a{cls} href="{esc(url)}">{esc(label)}</a>'


def public_url(path):
    return urljoin(BASE, path.removesuffix("index.html"))


def case_path(project):
    return project["id"] + ".html"


def source_url(project, target):
    if target.startswith("https://"):
        return target
    return f'{GITHUB}{project["repo"]}/blob/{project["revision"]}/{target}'


def localise_project(project, translation):
    result = {**project, **translation}
    if project.get("legacy"):
        return result
    for field in ("media", "feature_media"):
        if field in project:
            result[field] = {**project[field], **translation[field]}
    if "gallery" in project:
        result["gallery"] = [
            {**image, **localised} for image, localised in zip(project["gallery"], translation["gallery"], strict=True)
        ]
    result["sections"] = []
    if set(translation["sections"]) != {section["id"] for section in project["sections"]}:
        raise ValueError(f'{project["id"]}: mismatched translated section IDs')
    for section in project["sections"]:
        localised = translation["sections"][section["id"]]
        evidence = [
            (label, target) for label, (_, target) in zip(
                localised.get("evidenceLabels", []), section.get("evidence", []), strict=True
            )
        ]
        result["sections"].append({**section, **localised, "evidence": evidence})
    return result


class LocalisedLegacy(HTMLParser):
    """Translate visible copy and accessible labels without duplicating the English markup."""

    def __init__(self, body, translations):
        super().__init__(convert_charrefs=True)
        self.parts = []
        self.translations = translations
        self.feed(body)
        self.close()

    def translated(self, value):
        if any(char.isalpha() for char in value):
            return self.translations[value]
        return value

    def handle_data(self, data):
        core = data.strip()
        if not core:
            self.parts.append(data)
            return
        before, _, after = data.partition(core)
        self.parts.append(esc(before + self.translated(core) + after))

    def start(self, tag, attrs, ending):
        self.parts.append(f"<{tag}")
        for key, value in attrs:
            if key in {"alt", "aria-label"}:
                value = self.translated(value)
            if key == "href":
                if value in (
                    GITHUB + "distill-scientific-writing-method",
                    GITHUB + "evidence-based-scientific-writing-editor",
                ):
                    value += "/blob/main/README.zh-CN.md"
                elif value == "https://guanyuzooou.github.io/top-journal-palette-miner/":
                    value += "?lang=zh-CN"
            self.parts.append(f' {key}="{esc(value)}"' if value is not None else f" {key}")
        self.parts.append(ending)

    def handle_starttag(self, tag, attrs):
        self.start(tag, attrs, ">")

    def handle_startendtag(self, tag, attrs):
        self.start(tag, attrs, "/>")

    def handle_endtag(self, tag):
        self.parts.append(f"</{tag}>")


class Edition:
    def __init__(self, chinese, catalogue):
        self.chinese = chinese
        self.lang = "zh-CN" if chinese else "en"
        self.dir = ZH_DIR if chinese else ""
        self.root = "../" if chinese else ""
        self.ui = read_json(f"locale.{self.lang}.json")
        self.meta = read_json("projects.zh-CN.json") if chinese else catalogue
        self.categories = {
            item["id"]: self.meta["categories"][item["id"]]["label"] if chinese else item["label"]
            for item in catalogue["categories"]
        }
        if chinese and ({item["id"] for item in catalogue["projects"]} != set(self.meta["projects"])
                        or {item["id"] for item in catalogue["categories"]} != set(self.meta["categories"])):
            raise ValueError("The Chinese catalogue must cover the same project and category IDs as English.")
        self.projects = {
            project["id"]: localise_project(project, self.meta["projects"][project["id"]]) if chinese else project
            for project in catalogue["projects"]
        }

    def contact_links(self, css):
        if not CONFIG.get("contactApproved"):
            return ""
        contacts = (("email", self.ui["email"], "mailto:"), ("linkedin", "LinkedIn", ""), ("github", "GitHub", ""))
        return "\n".join(link(label, prefix + CONFIG[key], css) for key, label, prefix in contacts if CONFIG.get(key))

    def header(self, path):
        home = path == "index.html"
        prefix = "" if home else "index.html"
        nav = "\n".join(link(self.ui[label], prefix + "#" + anchor) for anchor, label in (
            ("work", "navResearch"), ("approach", "navMethod"), ("about", "navAbout"), ("contact", "navContact")
        ))
        other_lang = "en" if self.chinese else "zh-CN"
        other_path = ("../" if self.chinese else ZH_DIR) + ("" if home else path)
        ui = {key: esc(value) for key, value in self.ui.items()}
        return f'''<a class="skip-link" href="#main-content">{ui["skip"]}</a>
<header class="v2-header">
  <div class="v2-wrap v2-header-inner">
    <a class="v2-brand" href="./" aria-label="{ui["homeLink"]}">
      <span class="v2-brand-mark" aria-hidden="true">GZ</span>
      <span><strong>Guanyu Zou</strong><small>{ui["brand"]}</small></span>
    </a>
    <div class="v2-header-actions">
      <a class="v2-language" href="{other_path}" lang="{other_lang}" hreflang="{other_lang}">{ui["switchLabel"]}</a>
      <button type="button" class="v2-menu-toggle" aria-expanded="false" aria-controls="portfolio-navigation" hidden>{ui["menu"]}</button>
    </div>
    <nav id="portfolio-navigation" class="v2-nav" aria-label="{ui["navigation"]}">{nav}</nav>
  </div>
</header>'''

    def footer(self):
        return f'''<footer class="v2-footer">
  <div class="v2-wrap"><span>Guanyu Zou <span class="v2-footer-separator">·</span> {esc(self.ui["brand"])}</span>
    <nav aria-label="{esc(self.ui["contactLinks"])}">{self.contact_links("")}</nav>
  </div>
</footer>'''

    def page(self, title, description, path, body, legacy=False, research_nav=""):
        en_url = public_url(path)
        zh_url = public_url(ZH_DIR + path)
        alternate_links = "\n  ".join(
            f'<link rel="alternate" hreflang="{language}" href="{esc(url)}">'
            for language, url in (("en", en_url), ("zh-CN", zh_url), ("x-default", en_url))
        )
        return LAYOUT.substitute(
            language=self.lang,
            title=esc(title),
            description=esc(description),
            canonical=esc(zh_url if self.chinese else en_url),
            alternate_links=alternate_links,
            root=self.root,
            site_name=esc(self.ui["siteName"]),
            locale="zh_CN" if self.chinese else "en_GB",
            alternate_locale="en_GB" if self.chinese else "zh_CN",
            social=esc(urljoin(BASE, "assets/social-preview-v2.png")),
            social_alt=esc(self.ui["socialAlt"]),
            header=self.header(path),
            research_nav=research_nav,
            body_class="v2-legacy" if legacy else "v2-page",
            body=body if legacy else "\n".join(line.rstrip() for line in body.splitlines()),
            footer=self.footer(),
        )

    def picture(self, media, priority=False):
        file = media["file"]
        dimensions = ""
        if file.endswith(".png"):
            with (ROOT / file).open("rb") as image:
                image.seek(16)
                width, height = struct.unpack(">II", image.read(8))
            dimensions = f' width="{width}" height="{height}"'
        loading = 'fetchpriority="high"' if priority else 'loading="lazy"'
        return f'<img src="{self.root}{esc(file)}"{dimensions} alt="{esc(media["alt"])}" {loading} decoding="async">'

    def figure(self, project, media):
        source = media.get("source_url") or source_url(project, media["source"])
        image = self.root + media["file"]
        return f'''<figure class="v2-case-figure">
  {self.picture(media)}
  <figcaption>{esc(media["caption"])}
    <span>{link(self.ui["fullImage"], image)} <span aria-hidden="true">·</span> {link(self.ui["source"], source)}</span>
  </figcaption>
</figure>'''

    def project_summary(self, project, status=True):
        title = link(project["title"], case_path(project), "v2-project-link")
        state = f'<span class="v2-project-state">{esc(project["status"])}</span>' if status else ""
        return f'<h4>{title}</h4>{state}<p>{esc(project["summary"])}</p>'

    def project_list(self, group, status=True):
        return "\n".join(
            f'<li>{self.project_summary(project, status)}</li>'
            for project in self.projects.values() if project["group"] == group
        )

    def home(self):
        fields = {key: esc(value) for key, value in self.ui.items()}
        fields.update(
            headline=self.ui["headline"],
            heroImage=self.picture(self.projects["openfoam"]["feature_media"], priority=True),
            cvLink=f'<a class="v2-button" href="{self.root}assets/guanyu-zou-cv.pdf" download>{fields["cv"]}</a>',
            contacts=self.contact_links("v2-button"),
            doctoralProjects=self.project_list("doctoral", status=False),
            engineeringProjects=self.project_list("engineering"),
            knowledgeTitle=esc(self.categories["knowledge"]),
            knowledgeProjects=self.project_list("knowledge"),
            innovationTitle=esc(self.categories["innovation"]),
            independentProjects=self.project_list("innovation"),
            explorationProject=self.project_summary(self.projects["ai-for-science"], status=False),
        )
        return self.page(self.meta["title"], self.meta["description"], "index.html", HOME.substitute(fields))

    def case_section(self, project, section):
        citations = [
            f'<li>{link(label, source_url(project, source))}</li>' for label, source in section.get("evidence", [])
        ]
        evidence = (
            f'<ul class="v2-evidence-links" aria-label="{esc(self.ui["archiveLabel"])}">{"".join(citations)}</ul>'
            if citations else ""
        )
        return f'''<section class="v2-case-section" id="{esc(section["id"])}">
  <h2>{esc(section["title"])}</h2>
  <p>{esc(section["text"])}</p>
  {evidence}
</section>'''

    def case(self, project):
        repo = GITHUB + project["repo"]
        main = project["main"]
        revision = project["revision"]
        readme = f"{repo}/blob/main/{'README.zh-CN.md' if self.chinese else 'README.md'}"
        entry = project.get("entry")
        actions = [link(self.ui["primarySite"] if entry else self.ui["primaryReadme"], entry or readme,
                        "v2-button v2-button-primary")]
        actions.extend(link(label, url, "v2-button") for label, url in project.get("actions", []))
        group = project["group"]
        anchor = {"engineering": "research", "innovation": "lab"}.get(group, group)
        label = self.categories.get(group, self.ui["engineering"])
        images = [project[key] for key in ("media", "feature_media") if key in project] + project.get("gallery", [])
        sections = project["sections"]
        contents = "".join(f'<li>{link(section["title"], "#" + section["id"])}</li>' for section in sections)
        tags = "".join(f"<li>{esc(tag)}</li>" for tag in project["stack"])
        related = ""
        if project.get("related"):
            other = self.projects[project["related"]]
            relation = self.ui["companionEditor" if project["id"] == "writing-method" else "companionMethod"]
            related = f'<aside class="v2-related"><p>{esc(relation)}</p>{link(other["title"], case_path(other))}</aside>'
        body = f'''<header class="v2-case-header">
  <div class="v2-wrap">
    {link(label, "index.html#" + anchor, "v2-text-link")}
    <p class="v2-kicker">{esc(project["status"])}</p>
    <h1>{esc(project["title"])}</h1>
    <p class="v2-lead">{esc(project["summary"])}</p>
    <div class="v2-actions">{"".join(actions)}</div>
    <ul class="v2-tags" aria-label="{esc(self.ui["methods"])}">{tags}</ul>
  </div>
</header>
<div class="v2-wrap v2-case-content">
  <aside class="v2-case-aside">
    <nav aria-label="{esc(self.ui["caseSections"])}"><p class="v2-kicker">{esc(self.ui["caseSections"])}</p><ul>{contents}</ul></nav>
    <dl class="v2-versions" id="versions">
      <dt>{esc(self.ui["currentVersion"])}</dt><dd>{link(main[:7], repo + "/commit/" + main)}</dd>
      <dt>{esc(self.ui["archiveVersion"])}</dt><dd>{link(revision[:7], repo + "/commit/" + revision)}</dd>
    </dl>
    {link(self.ui["repo"], repo, "v2-text-link")}
  </aside>
  <div class="v2-case-main" id="case-overview">
    <p class="v2-case-outcome">{esc(project["outcome"])}</p>
    {self.figure(project, images[0]) if images else ""}
    {''.join(self.case_section(project, section) for section in sections)}
    {''.join(self.figure(project, image) for image in images[1:])}
    {related}
  </div>
</div>'''
        return self.page(project["title"] + " | Guanyu Zou", project["summary"], case_path(project), body)

    def legacy(self, project, translations):
        path = case_path(project)
        source = (ROOT / path).read_text(encoding="utf-8")
        body = re.search(r"<main\b[^>]*>\n?(.*?)\n?</main>", source, re.S)[1]
        if self.chinese:
            body = "".join(LocalisedLegacy(body, translations).parts)
        trail = ""
        if project["group"] == "doctoral":
            overview = link(self.ui["doctoral"], "index.html#doctoral-research")
            cases = []
            for target, label in DOCTORAL_CASES:
                current = ' aria-current="page"' if target == project["id"] else ""
                cases.append(f'<li><a href="{target}.html"{current}>{esc(self.ui[label])}</a></li>')
            trail = (f'<nav class="v2-research-nav" aria-label="{esc(self.ui["doctoral"])}">'
                     f'<div class="v2-wrap">{overview}<ul>{"".join(cases)}</ul></div></nav>')
        return self.page(project["title"] + " | Guanyu Zou", project["summary"], path, body, True, trail)


def translated_diagrams(translations):
    def replace(match):
        tag, body, closing = match.groups()
        return tag + (esc(translations[body]) if any(char.isalpha() for char in body) else body) + closing

    for name in LEGACY_DIAGRAMS:
        source = (ROOT / "assets" / name).read_text(encoding="utf-8")
        yield ZH_DIR + "assets/" + name, re.sub(
            r"(<(?:text|title|desc)\b[^>]*>)([^<]*)(</(?:text|title|desc)>)", replace, source
        )


def build(check):
    catalogue = read_json("projects.en.json")
    translations = read_json("legacy.zh-CN.json")
    outputs = {}
    for chinese in (False, True):
        edition = Edition(chinese, catalogue)
        outputs[edition.dir + "index.html"] = edition.home()
        for project in edition.projects.values():
            outputs[edition.dir + case_path(project)] = (
                edition.legacy(project, translations["text"]) if project.get("legacy") else edition.case(project)
            )

    urls = [public_url(name) for name in outputs]
    outputs["sitemap.xml"] = (
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{xml_escape(url)}</loc></url>\n" for url in urls) + "</urlset>\n"
    )
    outputs.update(translated_diagrams(translations["diagrams"]))
    stale = []
    for name, text in outputs.items():
        path = ROOT / name
        if check:
            if not path.is_file() or path.read_text(encoding="utf-8") != text:
                stale.append(name)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding="utf-8", newline="\n")
    if stale:
        raise SystemExit(f"Run python scripts/build.py. Stale outputs: {', '.join(stale)}")
    print(f"{'Verified' if check else 'Built'} {len(urls)} HTML pages, bilingual diagrams and sitemap.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check that generated files are current.")
    build(parser.parse_args().check)

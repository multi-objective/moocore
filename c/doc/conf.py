# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html
#
# Keep the look in line with python/doc/source/conf.py.

from datetime import date

project = "moocore"
year = date.today().year
author = "Manuel López-Ibáñez and Fergus Rooney"
copyright = f"2024-{year}, {author}"
github_url = f"https://github.com/multi-objective/{project}"

extensions = ["breathe"]

# Doxygen parses the headers (see ../Doxyfile) and Breathe renders its XML.
breathe_projects = {project: "../docs/xml"}
breathe_default_project = project
breathe_domain_by_extension = {"h": "c"}
# Breathe's function lookup rejects `restrict` without this.
cpp_id_attributes = ["restrict"]

add_function_parentheses = True
# Hide the class/module prefixes for objects in TOC entries (sidebar)
toc_object_entries_show_parents = "hide"

# -- Options for HTML output -------------------------------------------------
html_theme = "pydata_sphinx_theme"
html_title = f"{project} C API"
html_theme_options = {
    "github_url": github_url,
    "logo": {
        "text": html_title,
    },
    "navbar_align": "content",
    "navbar_end": ["theme-switcher", "navbar-icon-links"],
    "navbar_start": ["navbar-logo"],
    "navigation_with_keys": False,
    "secondary_sidebar_items": ["page-toc"],
    "show_toc_level": 2,  # On this page sidebar
}
# There is a single page, so the primary sidebar would be empty.
html_sidebars = {"index": []}
html_show_sourcelink = False
# Removes, from all docs, the copyright footer.
html_show_copyright = False
# Share the style sheet of the Python documentation.
html_static_path = ["../../python/doc/source/_static/css"]
html_css_files = ["custom.css"]
pygments_style = "sphinx"

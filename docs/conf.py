# Configuration file for the Sphinx documentation builder.
#
# For the full list of built-in configuration values, see the documentation:
# https://www.sphinx-doc.org/en/master/usage/configuration.html

# -- Project information -----------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#project-information
import pathlib
import sys


CURDIR = pathlib.Path(__file__).parent
sys.path.insert(0, str(CURDIR.parent))

project = 'JSON Web Tokens (JWTs) for Bittensor'
copyright = '2026, Cochise Ruhulessin'
author = 'Cochise Ruhulessin'
release = str.strip(open(CURDIR.parent.joinpath('VERSION'), 'r').read())

# -- General configuration ---------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#general-configuration

extensions = [
    'sphinx.ext.autodoc',
    'sphinx.ext.viewcode',
    'sphinx.ext.intersphinx',
    'sphinx.ext.napoleon',
    'sphinx.ext.githubpages',
    'sphinx_immaterial'
]

templates_path = ['_templates']
exclude_patterns = []



# -- Options for HTML output -------------------------------------------------
# https://www.sphinx-doc.org/en/master/usage/configuration.html#options-for-html-output

html_theme = 'python_docs_theme'
html_theme = 'sphinx_immaterial'
html_static_path = ['_static']
intersphinx_mapping = {
    'cryptography': ('https://cryptography.io/en/latest/',None),
    'python': ('https://docs.python.org/3', None),
}
add_module_names = False
autodoc_member_order = 'groupwise'
autodoc_class_signature = 'separated'
html_show_sourcelink = False

.. raw:: html

   <div class="prename">{{ module }}.</div>
   <div class="empty"></div>

{{ objname | escape | underline }}

.. currentmodule:: {{ module }}

.. autoclass:: {{ objname }}

{% if attributes %}
Attributes
~~~~~~~~~~


.. autosummary::
   :toctree:
{% for item in attributes %}
   ~{{ name }}.{{ item }}
{%- endfor %}
{% endif %}

{% set wanted_dunders = ['__call__', '__len__', '__iter__'] %}
{% set shown_methods = [] %}
{% for item in all_methods %}
   {%- if not item.startswith('_') or item in wanted_dunders %}
      {%- set _ = shown_methods.append(item) %}
   {%- endif %}
{% endfor %}

{% if shown_methods %}
Methods
~~~~~~~

.. autosummary::
   :toctree:
{% for item in shown_methods %}
   ~{{ name }}.{{ item }}
{%- endfor %}
{% endif %}

.. minigallery:: {{ module }}.{{ objname }} {% for meth in shown_methods %}{{ module }}.{{ objname }}.{{ meth }} {% endfor %}
   :add-heading: Gallery examples
   :heading-level: -

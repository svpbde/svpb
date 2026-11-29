from django.forms.widgets import CheckboxInput, ClearableFileInput
from django.utils.encoding import force_str
from django.utils.html import conditional_escape, escape
from django.utils.safestring import mark_safe


class AdvancedFileInput(ClearableFileInput):
    # see https://djangosnippets.org/snippets/2581/

    def __init__(self, *args, **kwargs):

        self.url_length = kwargs.pop('url_length', 30)
        self.preview = kwargs.pop('preview', True)
        self.image_width = kwargs.pop('image_width', 200)
        super().__init__(*args, **kwargs)

    def render(self, name, value, attrs=None, renderer=None):

        substitutions = {
            'initial_text': self.initial_text,
            'input_text': self.input_text,
            'clear_template': '',
            'clear_checkbox_label': self.clear_checkbox_label,
        }
        template = '%(input)s'

        substitutions['input'] = super(ClearableFileInput, self).render(name, value, attrs)

        if value and hasattr(value, "url"):

            template = self.template_with_initial
            if self.preview:
                substitutions['initial'] = (
                    '<a href="/{url}">{label}</a><br>\
                    <a href="{url}" target="_blank">'
                    '<img src="/{url}" width="{width}"></a><br>'
                ).format(
                    url=escape(value.url),
                    label='...'+escape(force_str(value))[-self.url_length:],
                    width=self.image_width,
                )
            else:
                substitutions['initial'] = '<a href="/{url}">{label}</a>'.format(
                    url=escape(value.url),
                    label='...'+escape(force_str(value))[-self.url_length:],
                )
            if not self.is_required:
                checkbox_name = self.clear_checkbox_name(name)
                checkbox_id = self.clear_checkbox_id(checkbox_name)
                substitutions['clear_checkbox_name'] = conditional_escape(checkbox_name)
                substitutions['clear_checkbox_id'] = conditional_escape(checkbox_id)
                substitutions['clear'] = CheckboxInput().render(checkbox_name, False, attrs={'id': checkbox_id})
                substitutions['clear_template'] = self.template_with_clear % substitutions

        return mark_safe(template % substitutions)

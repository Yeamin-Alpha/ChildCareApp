import re
from django.db import models
from django.template.defaultfilters import slugify


def unique_slugify(instance, value, slug_field_name="slug", queryset=None, slug_separator="-"):
    slug_field = instance._meta.get_field(slug_field_name)
    slug_len = slug_field.max_length

    slug = slugify(value)
    if slug_len:
        slug = slug[:slug_len]

    slug = _slug_strip(slug, slug_separator)
    original_slug = slug

    if queryset is None:
        queryset = instance.__class__._default_manager.all()
        if instance.pk:
            queryset = queryset.exclude(pk=instance.pk)

    next_num = 2
    while not slug or queryset.filter(**{slug_field_name: slug}).exists():
        slug = original_slug
        end = f"-{next_num}"

        if slug_len and len(slug) + len(end) > slug_len:
            slug = slug[: slug_len - len(end)]
            slug = _slug_strip(slug, slug_separator)

        slug = f"{slug}{end}"
        next_num += 1

    setattr(instance, slug_field.attname, slug)
    return slug


def _slug_strip(value, separator=None):
    if separator == "-" or not separator:
        re_sep = "-"
    else:
        re_sep = f"(?:-|{re.escape(separator)})"
        value = re.sub(f"{re_sep}+", separator, value)

    return re.sub(rf"^{re_sep}+|{re_sep}+$", "", value)


class AutoSlugField(models.SlugField):
    """
    Auto slug field that can generate a slug from other fields.
    Note: This is legacy-style. In modern Django, many projects use pre_save in model.save().
    """

    def __init__(self, prepopulate_from, *args, **kwargs):
        self.prepopulate_separator = kwargs.pop("prepopulate_separator", "-")
        self.prepopulate_from = prepopulate_from
        kwargs["blank"] = True
        super().__init__(*args, **kwargs)

    def pre_save(self, model_instance, add):
        current_slug = getattr(model_instance, self.attname)

        if current_slug not in (None, ""):
            slug_value = current_slug
        else:
            slug_value = self.prepopulate_separator.join(
                str(getattr(model_instance, field_name)) for field_name in self.prepopulate_from
            )

        if self.unique:
            return unique_slugify(model_instance, value=slug_value, slug_field_name=self.attname)
        return slugify(slug_value)[: self.max_length]

from django.utils.text import slugify

from apps.blog.models import Post

POST_SLUG_FALLBACK = "post"
FIRST_DUPLICATE_SUFFIX = 2

def build_unique_post_slug(title:str) -> str:
    max_length = Post._meta.get_field("slug").max_length
    slug_base = slugify(title) or POST_SLUG_FALLBACK
    slug_base = slug_base[:max_length]

    used_slugs = set(
        Post.objects.values_list(
            "slug",
            flat = True,
        )
    )

    post_slug = slug_base
    suffix = FIRST_DUPLICATE_SUFFIX

    while post_slug in used_slugs:
        ending = f"-{suffix}"
        available_length = max_length-len(ending)
        post_slug = f"{slug_base[:available_length]}{ending}"
        suffix += 1

    return post_slug
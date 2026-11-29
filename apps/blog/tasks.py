from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail

from apps.blog.models import Comment

@shared_task
def send_new_comment_email(comment_id: int) -> None:
    comment = (
    Comment.objects.select_related(
    "author",
    "post__author", 
    )
    .filter(pk=comment_id)
    .first()
    )

    if comment is None:
        return

    if comment.author_id == comment.post.author_id:
        return

    author_name = (
        f"{comment.author.first_name} "
        f"{comment.author.last_name}"
    ).strip()

    send_mail(
        subject=f'New comment on "{comment.post.title}"',
        message=(
            f"{author_name} wrote:\n\n"
            f"{comment.body}"
        ),
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[comment.post.author.email],
    )
from rest_framework.pagination import PageNumberPagination

POST_PAGE_SIZE = 10

class PostPagination(PageNumberPagination):
    page_size = POST_PAGE_SIZE
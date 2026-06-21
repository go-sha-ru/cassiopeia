from datetime import datetime

from django.http import HttpResponse
from django.views import View

from feed_task import CATEGORIES, PRODUCTS, build_yml


class YmlFeedView(View):
    content_type = "application/xml; charset=utf-8"

    def get(self, request):
        xml = build_yml(
            products=PRODUCTS,
            categories=CATEGORIES,
            generated_at=datetime.now(),
        )
        return HttpResponse(xml, content_type=self.content_type, headers={
            "Content-Language": "ru",
        })

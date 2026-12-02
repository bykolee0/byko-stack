def public_mobile(query, profile):
    return search(query, profile.default_page_size)

def web_catalog(query):
    return search(query, 30)

def partner_price(query):
    return search(query, query.size)

def search(q, page_size):
    if q.order != "price":
        return relevance_provider.search(q, size=page_size)
    pivot = decode_price_cursor(q.cursor) if q.cursor else None
    direction = q.direction
    if direction == "prev":
        rows = db.offers(q, below_price=pivot.price if pivot else None,
                         sort=("price desc",), limit=page_size)
        rows.reverse()
    else:
        rows = db.offers(q, above_price=pivot.price if pivot else None,
                         sort=("price asc",), limit=page_size)
    return wrap_price_search(rows, cursor_factory=encode_price_cursor)

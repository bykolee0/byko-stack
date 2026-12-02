from collections import Counter

def load_box_rows(db, box_id):
    return db.fetch_rows("select id,sku,units,cancelled_units from pack_row where box_id=?",
                         box_id)

def confirmed_cancellation(db, row_id, approved_units):
    with db.transaction():
        db.execute("update pack_row set cancelled_units=coalesce(cancelled_units,0)+?"
                   " where id=?", approved_units, row_id)
        db.append_cancellation_ledger(row_id, approved_units)

def original_counts(rows):
    counts = Counter()
    for row in rows:
        counts[row.sku] += row.units
    return counts

def picking_panel(db, box_id):
    return {"items": dict(original_counts(load_box_rows(db, box_id)))}

def packing_download(db, box_id):
    return render_csv(original_counts(load_box_rows(db, box_id)))

def print_pack_slip(db, box_id, layout):
    # PDF view expects a list, unlike the screen JSON.
    rows = [{"item": sku, "number": count}
            for sku, count in original_counts(load_box_rows(db, box_id)).items()]
    return render_pdf(layout, rows)

def create_box_label(db, label_service, box_id):
    counts = original_counts(load_box_rows(db, box_id))
    if not counts:
        return {"created": False}
    label_service.create(box_id, dict(counts))
    return {"created": True}

def customer_order_detail(db, order_id):
    rows = db.rows_for_order(order_id)
    return [{"sku": row.sku, "ordered": row.units,
             "cancelled": row.cancelled_units or 0} for row in rows]

def finance_summary(db, order_id):
    return db.read_payment_ledger(order_id)

def ticket(row):
    minutes = row.get("wait")
    if not minutes:
        return "직원 문의"
    return f"약 {minutes}분"


def board(row):
    minutes = row.get("wait")
    if minutes is None:
        return "확인 중"
    if minutes == 0:
        return "입장"
    return f"{minutes}분"

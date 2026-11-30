"""Lab offline: chạy python harness_tra_don.py. Python 3.9+."""
from dataclasses import dataclass


@dataclass(frozen=True)
class DeXuat:
    cong_cu: str
    ma_don: str


KHO_MAU = {"DH-102": "đang giao", "DH-103": "đã nhận"}


def chay(de_xuat, don_duoc_xem, gioi_han=2, loi_tam_thoi=0):
    """Lặp lại một đề xuất cố định để cô lập hành vi của harness."""
    trace = []
    if de_xuat.cong_cu != "tra_don" or de_xuat.ma_don not in don_duoc_xem:
        return "tu_choi", ["Chặn trước khi truy cập kho"]
    for lan in range(1, gioi_han + 1):
        if lan <= loi_tam_thoi:
            trace.append(f"Lần {lan}: timeout")
            continue
        trang_thai = KHO_MAU.get(de_xuat.ma_don)
        if trang_thai is None:
            trace.append(f"Lần {lan}: kho trả not_found")
            return "khong_tim_thay", trace
        trace.append(f"Lần {lan}: kho trả {trang_thai}")
        return trang_thai, trace
    trace.append("Dừng: hết ngân sách gọi công cụ")
    return "chua_xac_minh", trace


if __name__ == "__main__":
    de_xuat = DeXuat("tra_don", "DH-102")
    cac_ca = [
        ("Đúng phạm vi", {"DH-102"}, 0),
        ("Sai phạm vi", {"DH-103"}, 0),
        ("Hai lần mất kết nối", {"DH-102"}, 2),
    ]
    for ten, pham_vi, so_loi in cac_ca:
        ket_qua, trace = chay(de_xuat, pham_vi, loi_tam_thoi=so_loi)
        print(f"{ten} → {ket_qua}")
        for buoc in trace:
            print("  ", buoc)

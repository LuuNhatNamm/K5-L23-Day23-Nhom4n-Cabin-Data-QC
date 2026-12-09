"""kiem_cabin.py — script QC lô cabin, Day 23 · GĐ2 (bản học viên).

Chạy:   python src/kiem_cabin.py lo/CAB-B01 --out report.csv
Chấm thử trên lô luyện:  python src/kiem_cabin.py luyen/CAB-L01 --out r.csv
                         python src/cham_report.py r.csv luyen/dap_an_CAB-L01.csv

Mỗi dòng report là MỘT CÂU HỎI cho người kiểm, chưa phải kết luận (Day 21).
Cột report: phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet
  phan      : hoso | dms | oms
  doi_tuong : hoso -> tên file / consent_id / person_id / "ma_tran"
              dms  -> mã clip        oms -> image_id
  vi_tri    : dms  -> "start-end" (frame, tính cả hai đầu), để trống nếu cấp clip
              oms  -> "ann=<id>[;<id>...]"
              hoso -> tên cột liên quan: file | ghi_chu | consent_id | split; ô ma trận: "<phu_kien>|<light>"
  muc       : cao | tb | thap

Đã có sẵn (lấy từ script trong video Day 21, 22, 23):
  hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban
Phần TODO-1 … TODO-7 là phần bắt buộc của Lab. Phần TUỲ CHỌN (+) có điểm cộng.
Được nhờ trợ lý AI viết code, nhưng: quy tắc lấy từ guideline, không để AI đoán;
chạy thử trên dòng sai cố ý và dòng đúng trước khi tin; không dán ảnh mặt vào AI.
"""
import argparse, csv, json, math, os, re, statistics
from collections import Counter, defaultdict
from itertools import combinations

import numpy as np
from PIL import Image, ImageDraw

from cabin_chuan import (GIA_TRI, SU_KIEN, SO_FRAME_TOI_THIEU, SKELETON, EAR_DIEM, GHE,
                         THUOC_TINH_PERSON, CAP_POSE, MOC_DAU, NGUONG_POSE_VISIBLE,
                         doc_csv, ear_mat, mar, runs, doc_coco)

FLAGS = []
def flag(phan, doi_tuong, vi_tri, quy_tac, muc, bai, chi_tiet):
    FLAGS.append(dict(phan=phan, doi_tuong=str(doi_tuong), vi_tri=vi_tri, quy_tac=quy_tac,
                      muc=muc, bai=bai, chi_tiet=chi_tiet))

def gop_frame(frames, gap=1):
    """[3,4,5,9,10] -> [[3,5],[9,10]]: gộp frame liền nhau để báo theo đoạn."""
    out = []
    for f in sorted(set(frames)):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

# =====================================================================
# Nạp lô — đã viết sẵn, không cần sửa
# =====================================================================
def nap_lo(lo):
    L = {}
    hd, dd, od = (os.path.join(lo, x) for x in ("hoso", "dms", "oms"))
    L["manifest"] = doc_csv(os.path.join(hd, "manifest.csv"))
    L["nguoi"] = {r["person_id"]: r for r in doc_csv(os.path.join(hd, "nguoi_tham_gia.csv"))}
    L["phieu"] = {r["consent_id"]: r for r in doc_csv(os.path.join(hd, "phieu_dong_y.csv"))}
    L["chia_tap"] = {r["file"]: r["split"] for r in doc_csv(os.path.join(hd, "chia_tap.csv"))}
    L["kich_ban"] = {r["scenario"]: r for r in doc_csv(os.path.join(hd, "kich_ban.csv"))}
    L["muc_tieu"] = json.load(open(os.path.join(hd, "muc_tieu.json"), encoding="utf-8"))
    # DMS
    L["frames"] = defaultdict(list)                    # clip -> list dòng frames.csv (đã sắp theo frame)
    for r in doc_csv(os.path.join(dd, "frames.csv")):
        L["frames"][r["clip"]].append(r)
    for c in L["frames"]:
        L["frames"][c].sort(key=lambda r: int(r["frame"]))
    L["events"] = defaultdict(list)                    # clip -> list dòng events.csv
    for r in doc_csv(os.path.join(dd, "events.csv")):
        L["events"][r["clip"]].append(r)
    L["diem"] = defaultdict(list)                      # (clip, frame) -> list dòng face_points.csv
    with open(os.path.join(dd, "face_points.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            L["diem"][(r["clip"], int(r["frame"]))].append(r)
    # OMS
    L["coco"], L["ten_lop"] = doc_coco(os.path.join(od, "instances_default.json"))
    L["anh"] = defaultdict(list)                       # image_id -> list annotation
    for a in L["coco"]["annotations"]:
        L["anh"][a["image_id"]].append(a)
    L["pose"] = defaultdict(dict)                      # person_ann_id -> {point: dòng pose_points.csv}
    for r in doc_csv(os.path.join(od, "pose_points.csv")):
        L["pose"][int(r["person_ann_id"])][int(r["point"])] = r
    L["vung_ghe"] = json.load(open(os.path.join(od, "so_do_ghe.json"), encoding="utf-8"))["vung"]
    return L

def diem_dung_duoc(L, clip, frame):
    """dict point_id -> (x, y) cho các điểm có toạ độ và không Outside."""
    return {int(p["point_id"]): (float(p["x"]), float(p["y"]))
            for p in L["diem"][(clip, frame)] if p["x"] != "" and p["outside"] == "0"}

# =====================================================================
# ĐÃ CÓ SẴN — bản cơ bản theo video
# =====================================================================
def hoso_danh_tinh_co_ban(L):
    """Video Day 23 · chặng 2: check_danh_tinh.py. Chỉ bắt dạng Ho_Ten và chữ GPS."""
    bt = re.compile(r"[A-Z][a-z]+_[A-Z][a-z]+|GPS|gps")
    for r in L["manifest"]:
        if bt.search(r["file"] + " " + r["ghi_chu"]):
            flag("hoso", r["file"], "file+ghi_chu", "danh_tinh", "cao", "Ô 2", "DANH TINH")

def dms_bang_su_kien(L):
    """Video Day 21 · chặng 5: check_events.py (đã sửa: nhắm mắt <= 15 frame là quá ngắn)."""
    for clip, evs in L["events"].items():
        for e in evs:
            s, t, ten = int(e["start"]), int(e["end"]), e["event"]
            if t < s:
                flag("dms", clip, f"{t}-{s}", "end_nho_hon_start", "cao", "DMS", f"dòng {e['row']}: end < start")
                continue
            if t - s + 1 < SO_FRAME_TOI_THIEU.get(ten, 1):
                flag("dms", clip, f"{s}-{t}", "su_kien_qua_ngan", "cao", "DMS", f"dòng {e['row']}: {ten} {t-s+1} frame")

def oms_bai1_co_ban(L):
    """Video Day 22 (kiem_oms.py) + Day 23 (check_oms.py đã sửa: chỉ đếm person, trừ 1 người lớn + 1 trẻ)."""
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        ghe = defaultdict(list)
        for a in anns:
            if ten[a["category_id"]] != "person":
                continue
            at = a.get("attributes", {})
            thieu = [k for k in ("seat", "age", "belt") if not at.get(k)]
            if thieu:
                flag("oms", img, f"ann={a['id']}", "thieu_thuoc_tinh", "cao", "Bài 1", "THIEU " + ",".join(thieu))
            if at.get("age") == "child" and at.get("seat") == "S1":
                flag("oms", img, f"ann={a['id']}", "tre_ghe_lai", "cao", "Bài 1", "TRE O GHE LAI")
            if at.get("seat"):
                ghe[at["seat"]].append(a)
        for s, ps in ghe.items():
            tuoi = [p.get("attributes", {}).get("age") or "chua_gan" for p in ps]
            if len(ps) > 1 and not (len(ps) == 2 and {"adult", "child"} == set(tuoi)):
                flag("oms", img, "ann=" + ";".join(str(p["id"]) for p in ps), "trung_ghe", "cao", "Bài 1", f"ghế {s}: {tuoi}")

# =====================================================================
# TODO — BẮT BUỘC
# =====================================================================
def todo1_hoso_phieu(L):
    """TODO-1 (Ô 2). Thay hoso_thieu_phieu_co_ban bằng kiểm phiếu thật sự:
    - chỉ clip source=real mới cần phiếu (synthetic không có người thật);
    - consent_id phải có trong phieu_dong_y.csv và đúng person_id của clip;
    - phiếu hợp lệ: đủ 6 ô tick (muc_dich, du_lieu, thoi_han, rut_lai, lien_he, don_vi),
      nguoi_tick = nguoi_tham_gia (tự nguyện), trang_thai khác da_rut.
    Gợi ý: báo theo từng file của manifest, doi_tuong = tên file.
    """
    muc_bat_buoc = ("muc_dich", "du_lieu", "thoi_han", "rut_lai", "lien_he", "don_vi")
    for dong in L["manifest"]:
        if dong["source"] != "real":
            continue

        ma_phieu = dong["consent_id"].strip()
        phieu = L["phieu"].get(ma_phieu)
        if not ma_phieu:
            quy_tac, chi_tiet = "thieu_phieu", "Dữ liệu thật thiếu mã phiếu"
        elif phieu is None:
            quy_tac, chi_tiet = "phieu_khong_ton_tai", f"Không tìm thấy phiếu {ma_phieu}"
        elif phieu["person_id"] != dong["person_id"]:
            quy_tac = "phieu_sai_nguoi"
            chi_tiet = f"Phiếu {ma_phieu} thuộc {phieu['person_id']}, file thuộc {dong['person_id']}"
        else:
            ly_do = []
            thieu_muc = [muc for muc in muc_bat_buoc if phieu[muc] != "1"]
            if thieu_muc:
                ly_do.append("thiếu tick " + ", ".join(thieu_muc))
            if phieu["nguoi_tick"] != "nguoi_tham_gia":
                ly_do.append("người tick không phải người tham gia")
            if phieu["trang_thai"] == "da_rut":
                ly_do.append("đã rút đồng ý")
            if not ly_do:
                continue
            quy_tac = "phieu_khong_hop_le"
            chi_tiet = f"Phiếu {ma_phieu}: " + "; ".join(ly_do)

        flag("hoso", dong["file"], "consent_id", quy_tac, "cao", "Ô 2", chi_tiet)

def todo2_hoso_chia_tap_ma_tran(L):
    """TODO-2 (Ô 1, Ô 3).
    a) chia_tap.csv: synthetic không được nằm ở test; một person_id không được có clip ở cả train và test
       (báo doi_tuong = person_id).
    b) Ma trận phủ: đếm clip THẬT theo (phu_kien của người, light). Phụ kiện lấy từ nguoi_tham_gia.csv
       qua person_id. Ô nào < muc_tieu.json["muc_tieu_moi_o"] -> flag("hoso", "ma_tran", "kinh|ham", "o_thieu", ...).
    """
    tap_theo_nguoi = defaultdict(set)
    so_clip_theo_o = Counter()
    for dong in L["manifest"]:
        ten_file = dong["file"]
        tap = L["chia_tap"].get(ten_file)
        if dong["source"] in {"synth", "synthetic"} and tap == "test":
            flag("hoso", ten_file, "split", "synth_trong_test", "cao", "Ô 3",
                 "Dữ liệu synthetic nằm trong tập test")

        ma_nguoi = dong["person_id"]
        if ma_nguoi and tap in {"train", "test"}:
            tap_theo_nguoi[ma_nguoi].add(tap)

        nguoi = L["nguoi"].get(ma_nguoi)
        if dong["source"] == "real" and nguoi is not None:
            so_clip_theo_o[nguoi["phu_kien"], dong["light"]] += 1

    for ma_nguoi, cac_tap in tap_theo_nguoi.items():
        if cac_tap == {"train", "test"}:
            flag("hoso", ma_nguoi, "split", "ro_ri_nguoi", "cao", "Ô 3",
                 "Cùng người xuất hiện trong cả train và test")

    muc_tieu = L["muc_tieu"]
    toi_thieu = muc_tieu["muc_tieu_moi_o"]
    for phu_kien in muc_tieu["hang"]:
        for light in muc_tieu["cot"]:
            so_clip = so_clip_theo_o[phu_kien, light]
            if so_clip < toi_thieu:
                flag("hoso", "ma_tran", f"{phu_kien}|{light}", "o_thieu", "tb", "Ô 1",
                     f"{so_clip} clip thật, mục tiêu {toi_thieu}")

def todo3_dms_su_kien_vs_frame(L):
    """TODO-3 (DMS). Đối chiếu hai chiều giữa events.csv và nhãn từng frame:
    a) trong một sự kiện eyes_closed không được có frame eye=open; sự kiện yawn/phone phải có
       ít nhất một nửa số frame mouth=yawn / gaze=phone;
    b) đoạn eye=closed liên tục >= 16 frame, mouth=yawn >= 30, gaze=phone >= 30 mà không có
       sự kiện cùng loại phủ ít nhất một nửa -> thiếu sự kiện.
    Hàm runs() trong cabin_chuan trả về các đoạn liên tiếp.
    Sau giờ thực hành, bổ sung nhãn frame ngoài GIA_TRI và hai sự kiện cùng loại chồng nhau.
    Dùng các mã quy tắc trong bảng mã QC để report được chấm đúng loại lỗi.
    """
    cau_hinh = {
        "eyes_closed": ("eye", "closed", SO_FRAME_TOI_THIEU["eyes_closed"]),
        "yawn": ("mouth", "yawn", SO_FRAME_TOI_THIEU["yawn"]),
        "phone": ("gaze", "phone", SO_FRAME_TOI_THIEU["phone"]),
    }

    for clip, rows in L["frames"].items():
        theo_frame = {int(r["frame"]): r for r in rows}

        nhan_sai = defaultdict(list)
        for frame, r in theo_frame.items():
            for cot, gia_tri in GIA_TRI.items():
                if r.get(cot) not in gia_tri:
                    nhan_sai[(cot, r.get(cot, ""))].append(frame)
        for (cot, gia_tri), frames_sai in nhan_sai.items():
            for start, end in gop_frame(frames_sai):
                flag("dms", clip, f"{start}-{end}", "gia_tri_khong_hop_le", "cao", "DMS",
                     f"{cot}={gia_tri!r} ngoài tập giá trị")

        su_kien = []
        su_kien_lech = []
        for e in L["events"].get(clip, []):
            ten = e["event"]
            start, end = int(e["start"]), int(e["end"])
            if ten not in SU_KIEN:
                flag("dms", clip, f"{min(start, end)}-{max(start, end)}",
                     "gia_tri_khong_hop_le", "cao", "DMS",
                     f"dòng {e['row']}: event={ten!r} ngoài tập giá trị")
                continue

            dao_chieu = start > end
            su_kien.append((ten, min(start, end), max(start, end), e["row"], dao_chieu))
            if dao_chieu or end - start + 1 < SO_FRAME_TOI_THIEU[ten]:
                continue

            cot, nhan, _ = cau_hinh[ten]
            trong_doan = [r for frame, r in theo_frame.items() if start <= frame <= end]
            if not trong_doan:
                continue
            so_khop = sum(r.get(cot) == nhan for r in trong_doan)
            sai = (any(r.get("eye") == "open" for r in trong_doan)
                   if ten == "eyes_closed" else so_khop * 2 < len(trong_doan))
            if sai:
                mo_ta = (f"dòng {e['row']}: eyes_closed có frame eye=open"
                         if ten == "eyes_closed"
                         else f"dòng {e['row']}: {ten} khớp {so_khop}/{len(trong_doan)} frame")
                su_kien_lech.append({
                    "ten": ten, "start": start, "end": end,
                    "row": e["row"], "mo_ta": mo_ta,
                })

        hop_le = [e for e in su_kien if not e[4]]
        for i, a in enumerate(hop_le):
            for b in hop_le[i + 1:]:
                if a[0] == b[0] and max(a[1], b[1]) <= min(a[2], b[2]):
                    flag("dms", clip, f"{max(a[1], b[1])}-{min(a[2], b[2])}",
                         "chong_lan", "cao", "DMS",
                         f"dòng {a[3]} và {b[3]}: hai sự kiện {a[0]} chồng nhau")

        thieu_su_kien = []
        for ten, (cot, nhan, toi_thieu) in cau_hinh.items():
            if not theo_frame:
                continue
            first, last = min(theo_frame), max(theo_frame)
            day_nhan = [theo_frame.get(frame, {}).get(cot) == nhan
                        for frame in range(first, last + 1)]
            for a, b in runs(day_nhan):
                start, end = first + a, first + b
                do_dai = end - start + 1
                if do_dai < toi_thieu:
                    continue
                co_su_kien = any(
                    ev_ten == ten and min(end, ev_end) - max(start, ev_start) + 1 >= (do_dai + 1) // 2
                    for ev_ten, ev_start, ev_end, _, _ in su_kien
                )
                if not co_su_kien:
                    thieu_su_kien.append({
                        "ten": ten, "start": start, "end": end,
                        "mo_ta": f"nhãn {cot}={nhan} liên tục {do_dai} frame, chưa có sự kiện phủ đủ",
                    })

        # Một sự kiện lệch và một đoạn nhãn cùng loại thường là cùng một lỗi lệch vị trí.
        ung_vien = []
        for i, ev in enumerate(su_kien_lech):
            for j, doan in enumerate(thieu_su_kien):
                if ev["ten"] == doan["ten"]:
                    khoang_cach = max(0, doan["start"] - ev["end"], ev["start"] - doan["end"])
                    ung_vien.append((khoang_cach, i, j))
        da_ghep_ev, da_ghep_doan = set(), set()
        for _, i, j in sorted(ung_vien):
            if i in da_ghep_ev or j in da_ghep_doan:
                continue
            da_ghep_ev.add(i)
            da_ghep_doan.add(j)
            ev, doan = su_kien_lech[i], thieu_su_kien[j]
            flag("dms", clip, f"{min(ev['start'], doan['start'])}-{max(ev['end'], doan['end'])}",
                 "su_kien_vs_frame", "cao", "DMS", ev["mo_ta"] + "; " + doan["mo_ta"])

        for i, ev in enumerate(su_kien_lech):
            if i not in da_ghep_ev:
                flag("dms", clip, f"{ev['start']}-{ev['end']}", "su_kien_vs_frame", "cao", "DMS",
                     ev["mo_ta"])
        for i, doan in enumerate(thieu_su_kien):
            if i not in da_ghep_doan:
                flag("dms", clip, f"{doan['start']}-{doan['end']}", "frame_thieu_su_kien", "cao", "DMS",
                     doan["mo_ta"])

def todo4_dms_ear(L):
    """TODO-4 (DMS × Bài 3). EAR đối chiếu nhãn eye — NGƯỠNG THEO TỪNG CLIP.
    - EAR mỗi mắt: ear_mat(diem, "mattrai") / ear_mat(diem, "matphai") (6 trên 8 điểm, xem cabin_chuan).
    - Mức "mắt mở" của clip = trung vị EAR ở các frame eye=open của chính clip đó.
    - Cờ đoạn >= 5 frame: eye=open mà EAR < 45% mức mở (mỗi mắt xét riêng).
    Đừng dùng một ngưỡng chung 0,2 cho mọi người: thử rồi xem clip đeo kính trong lô luyện.
    Mỗi cờ là câu hỏi: nhãn sai (mắt nhắm thật) hay điểm Bài 3 sai (lóa kính)? -> mở video.
    """
    for clip, rows in L["frames"].items():
        theo_frame = {int(r["frame"]): r for r in rows}
        if not theo_frame:
            continue

        ear = {mat: {} for mat in ("mattrai", "matphai")}
        for frame in theo_frame:
            diem = diem_dung_duoc(L, clip, frame)
            for mat in ear:
                ear[mat][frame] = ear_mat(diem, mat)

        cac_doan_thap = defaultdict(set)
        first, last = min(theo_frame), max(theo_frame)
        for mat, values in ear.items():
            mo = [values[frame] for frame, r in theo_frame.items()
                  if r["eye"] == "open" and values[frame] is not None]
            if not mo:
                continue
            nguong = statistics.median(mo) * 0.45
            thap = {
                frame for frame, r in theo_frame.items()
                if r["eye"] == "open" and values[frame] is not None and values[frame] < nguong
            }
            day_thap = [frame in thap for frame in range(first, last + 1)]
            for start, end in runs(day_thap):
                if end - start + 1 >= 5:
                    cac_doan_thap[mat].update(range(first + start, first + end + 1))

        tat_ca_frame_thap = set().union(*cac_doan_thap.values()) if cac_doan_thap else set()
        for start, end in gop_frame(tat_ca_frame_thap):
            cac_mat = [
                mat for mat, frames_thap in cac_doan_thap.items()
                if any(start <= frame <= end for frame in frames_thap)
            ]
            chi_tiet = "; ".join(
                f"{mat}: EAR dưới 45% mức mở của clip"
                for mat in cac_mat
            )
            flag("dms", clip, f"{start}-{end}", "ear_vs_nhan", "cao", "DMS × Bài 3", chi_tiet)

def todo5_bai3_cau_truc(L):
    """TODO-5 (Bài 3, Facial Landmark 50). Với mỗi (clip, frame):
    - Point ID lặp trong group; skeleton thiếu hẳn (mọi điểm của skeleton không có dòng nào);
    - điểm vừa occluded=1 vừa outside=1;
    - trái/phải THEO ẢNH: trung bình x của mattrai (14–21) phải nhỏ hơn matphai (22–29);
      longmaytrai (0–4) nhỏ hơn longmayphai (5–9).
    Gộp các frame liền nhau bằng gop_frame() để báo theo đoạn.
    """
    rules = defaultdict(lambda: defaultdict(list))      # (quy_tac, chi_tiet) -> clip -> [frame]
    ds_skel = {k: set(v) for k, v in SKELETON.items()}
    def xs(rows, ids):
        return [float(r["x"]) for r in rows if int(r["point_id"]) in ids and r["x"] != ""]
    for (clip, fr), rows in sorted(L["diem"].items()):
        dem = Counter(int(r["point_id"]) for r in rows)
        if any(n > 1 for n in dem.values()):
            rules[("trung_point_id", "point_id lặp")][clip].append(fr)
        co = set(dem)
        for ten, ids in ds_skel.items():
            if not (co & ids):
                rules[("thieu_skeleton", "thiếu hẳn " + ten)][clip].append(fr)
        if any(r["occluded"] == "1" and r["outside"] == "1" for r in rows):
            rules[("occ_va_out", "occluded=1 và outside=1")][clip].append(fr)
        for tr, ph, mota in (("mattrai", "matphai", "mắt"), ("longmaytrai", "longmayphai", "lông mày")):
            a, b = xs(rows, ds_skel[tr]), xs(rows, ds_skel[ph])
            if a and b and statistics.mean(a) >= statistics.mean(b):
                rules[("dao_trai_phai", f"{mota} trái/phải bị đảo theo ảnh")][clip].append(fr)
    for (quy_tac, ct), theo_clip in rules.items():
        for clip, frames in theo_clip.items():
            for s, t in gop_frame(frames):
                flag("dms", clip, f"{s}-{t}", quy_tac, "cao", "Bài 3", ct)

def ve_mat_na(phan_doan, kich_thuoc):
    """Gộp các polygon COCO của một nhãn thành mặt nạ nhị phân."""
    hinh = Image.new("1", kich_thuoc)
    ve = ImageDraw.Draw(hinh)
    for polygon in phan_doan:
        if len(polygon) >= 6 and len(polygon) % 2 == 0:
            ve.polygon(list(zip(polygon[::2], polygon[1::2])), fill=1)
    return np.asarray(hinh, dtype=bool)


def co_tay_nhin_thay(pose, kich_thuoc):
    rong, cao = kich_thuoc
    vi_tri = {}
    for so_diem in (10, 11):
        diem = pose.get(so_diem)
        if not diem or diem["occluded"] != "0" or diem["outside"] != "0":
            continue
        if diem["x"] == "" or diem["y"] == "":
            continue

        x, y = float(diem["x"]), float(diem["y"])
        if 0 <= x < rong and 0 <= y < cao:
            vi_tri[so_diem] = (int(x), int(y))
    return vi_tri


def todo6_bai2_mat_na(L):
    """Kiểm dây chéo thiếu, mặt nạ phủ cổ tay Visible và mặt nạ trùng."""
    for anh in L["coco"]["images"]:
        ma_anh = anh["id"]
        kich_thuoc = (anh["width"], anh["height"])
        nguoi, mat_na = [], []
        for nhan in L["anh"].get(ma_anh, ()):
            lop = L["ten_lop"][nhan["category_id"]]
            thuoc_tinh = nhan.get("attributes", {})
            if lop == "person":
                co_tay = co_tay_nhin_thay(L["pose"].get(nhan["id"], {}), kich_thuoc)
                nguoi.append((nhan["id"], thuoc_tinh, co_tay))
            elif lop == "seatbelt":
                pixel = ve_mat_na(nhan.get("segmentation") or [], kich_thuoc)
                dien_tich = np.count_nonzero(pixel)
                if dien_tich:
                    mat_na.append((nhan["id"], thuoc_tinh, pixel, dien_tich))

        ghe_co_day_cheo = {at.get("seat") for _, at, _, _ in mat_na if at.get("part") == "diagonal"}
        for ma_nguoi, at, _ in nguoi:
            ghe = at.get("seat")
            if at.get("belt") == "fastened" and ghe and ghe not in ghe_co_day_cheo:
                flag("oms", ma_anh, f"ann={ma_nguoi}", "thieu_mat_na", "cao", "Bài 2",
                     f"Ghế {ghe} có belt=fastened nhưng thiếu mặt nạ dây chéo")

        for ma_mat_na, at, pixel, _ in mat_na:
            if at.get("part") != "diagonal":
                continue
            for ma_nguoi, _, co_tay in nguoi:
                diem_bi_phu = [str(diem) for diem, (x, y) in co_tay.items() if pixel[y, x]]
                if diem_bi_phu:
                    flag("oms", ma_anh, f"ann={ma_mat_na};{ma_nguoi}", "mat_na_phu_tay", "cao", "Bài 2",
                         f"Dây chéo {at.get('seat')} phủ cổ tay Visible " + ", ".join(diem_bi_phu))

        for (ma_a, _, a, dt_a), (ma_b, _, b, dt_b) in combinations(mat_na, 2):
            trung = np.count_nonzero(a & b)
            dien_tich_nho = min(dt_a, dt_b)
            if trung * 10 > dien_tich_nho * 3:
                ty_le = trung / dien_tich_nho
                flag("oms", ma_anh, f"ann={ma_a};{ma_b}", "mat_na_trung", "cao", "Bài 2",
                     f"Chồng {ty_le:.1%} diện tích mặt nạ nhỏ hơn")


def todo7_bai4_pose(L):
    """TODO-7 (Bài 4, pose 17 điểm, L = trái ảnh = số lẻ).
    - person không có skeleton nào;
    - điểm vừa occluded=1 vừa outside=1;
    - dưới 6 điểm Visible mà scope khác UNCERTAIN_SCOPE (khi còn mốc đầu 1–5);
    - L/R theo ảnh: x(7) < x(6) và x(13) < x(12). KHÔNG kiểm cổ tay: khoanh tay là hợp lệ.
    """
    ten = L["ten_lop"]
    for img, anns in L["anh"].items():
        for p in anns:
            if ten[p["category_id"]] != "person":
                continue
            pid = p["id"]
            pts = L["pose"].get(pid)
            if not pts:
                flag("oms", img, f"ann={pid}", "thieu_pose", "cao", "Bài 4", "person không có skeleton")
                continue
            if any(r["occluded"] == "1" and r.get("outside", "0") == "1" for r in pts.values()):
                flag("oms", img, f"ann={pid}", "pose_occ_out", "cao", "Bài 4", "điểm vừa occluded vừa outside")
            def thay(r):
                return r["x"] != "" and r["occluded"] != "1" and r.get("outside", "0") != "1"
            n_thay = sum(thay(r) for r in pts.values())
            scope = next(iter(pts.values())).get("scope", "").strip()
            con_dau = any(k in pts and pts[k]["x"] != "" for k in MOC_DAU)
            if n_thay < NGUONG_POSE_VISIBLE and con_dau and scope != "UNCERTAIN_SCOPE":
                flag("oms", img, f"ann={pid}", "pose_thieu_scope", "cao", "Bài 4", f"{n_thay} điểm Visible, scope={scope!r}")
            def x(k):
                r = pts.get(k)
                return float(r["x"]) if r and r["x"] != "" and r.get("outside", "0") != "1" else None
            for (l, r_, ten_) in ((7, 6, "vai"), (13, 12, "hông")):
                xl, xr = x(l), x(r_)
                if xl is not None and xr is not None and not xl < xr:
                    flag("oms", img, f"ann={pid}", "pose_dao_lr", "cao", "Bài 4", f"{ten_}: x({l})={xl:.0f} không nhỏ hơn x({r_})={xr:.0f}")

# =====================================================================
# TUỲ CHỌN (+)
# =====================================================================
def tuychon_danh_tinh_nang_cao(L):
    """(+) Bắt cả 'tran.thi.binh_...' (họ phổ biến, chữ thường), toạ độ không có chữ GPS,
    biển số kiểu 30A-512.34. Và đừng cờ 'GPS tắt' — không có toạ độ thì không lộ vị trí."""
    pass

def tuychon_dms_mar_kich_ban(L):
    """(+) MAR (môi trong 42/46, 44/48) cao >= 10 frame mà mouth không phải yawn; số sự kiện
    theo kich_ban.csv (cột su_kien_ky_vong) khác số sự kiện đã gán -> cờ cấp clip (vi_tri trống)."""
    pass

def tuychon_oms_nang_cao(L):
    """(+) seat theo hông (trung điểm pose 12–13 nằm trong vùng ghế nào, so_do_ghe.json);
    belt=fastened mà hai vai không Visible; person nằm trong box child_seat nhưng khác seat;
    child_seat không có trẻ -> ứng viên 'ghế trống hay thiếu nhãn trẻ' (mức thấp, phải mở ảnh)."""
    pass

def tuychon_bai3_vi_tri(L):
    """(+) điểm ngoài hộp mặt; skeleton nhảy > 10% bề rộng mặt giữa hai frame;
    thứ tự dọc mắt < mũi < miệng (mức thấp: mặt ngửa với camera táp-lô là hợp lệ)."""
    pass

# =====================================================================
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lo"); ap.add_argument("--out", default="report.csv")
    a = ap.parse_args()
    L = nap_lo(a.lo)
    for fn in (hoso_danh_tinh_co_ban, dms_bang_su_kien, oms_bai1_co_ban,
               todo1_hoso_phieu, todo2_hoso_chia_tap_ma_tran, todo3_dms_su_kien_vs_frame, todo4_dms_ear,
               todo5_bai3_cau_truc, todo6_bai2_mat_na, todo7_bai4_pose,
               tuychon_danh_tinh_nang_cao, tuychon_dms_mar_kich_ban, tuychon_oms_nang_cao, tuychon_bai3_vi_tri):
        fn(L)
    with open(a.out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["phan", "doi_tuong", "vi_tri", "quy_tac", "muc", "bai", "chi_tiet"])
        w.writeheader(); w.writerows(FLAGS)
    c = Counter((x["phan"], x["quy_tac"]) for x in FLAGS)
    print(f"{len(FLAGS)} cờ -> {a.out}")
    for (p, q), n in sorted(c.items()):
        print(f"  {p:5s} {q:22s} {n}")

if __name__ == "__main__":
    main()

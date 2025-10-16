import gspread
import pandas as pd
from google.oauth2.service_account import Credentials

# --- 1. Kết nối Google Sheets ---
SERVICE_ACCOUNT_FILE = "service_account.json"
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]

creds = Credentials.from_service_account_file(SERVICE_ACCOUNT_FILE, scopes=SCOPES)
client = gspread.authorize(creds)

# --- 2. Mở Google Sheet theo URL ---
SHEET_URL = "https://docs.google.com/spreadsheets/d/14eC8LLEpwG-1LgY1GSorAxZxDi_ipceZdHoFaAOihiw/edit"
sheet = client.open_by_url(SHEET_URL)

# --- 3. Lấy dữ liệu từ sheet "Theo nhóm" ---
ws = sheet.worksheet("Theo nhóm")

values = ws.get_all_values()
header = values[4]  # Dòng tiêu đề (dòng 5 trong sheet)
data = values[5:]   # Dữ liệu bắt đầu từ dòng 6

df = pd.DataFrame(data, columns=header)

# --- 4. Chuyển đổi dữ liệu số ---
for col in ["Chuyên Cần", "Điểm cộng"]:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# --- 5. Tính điểm cuối kỳ ---
df["Điểm cuối kỳ"] = (df["Chuyên Cần"] * 0.7 + df["Điểm cộng"] * 0.3).round(2)

# --- 6. Tính điểm trung bình nhóm ---
group_avg = (
    df.groupby("Nhóm", as_index=False)["Điểm cuối kỳ"]
    .mean()
    .rename(columns={"Điểm cuối kỳ": "Điểm TB nhóm"})
)

# --- 7. Xếp hạng giảm dần (đồng hạng nếu bằng điểm) ---
group_avg["Xếp hạng"] = group_avg["Điểm TB nhóm"].rank(ascending=False, method="min").astype(int)
group_avg = group_avg.sort_values(by=["Điểm TB nhóm"], ascending=False)

print("✅ Bảng xếp hạng nhóm:")
print(group_avg)

# --- 8. Ghi kết quả vào Google Sheet mới ---
sheet_name = "Xếp hạng nhóm"
try:
    ws_rank = sheet.worksheet(sheet_name)
    ws_rank.clear()
except gspread.exceptions.WorksheetNotFound:
    ws_rank = sheet.add_worksheet(title=sheet_name, rows=str(len(group_avg)+10), cols="10")

ws_rank.update([group_avg.columns.values.tolist()] + group_avg.values.tolist())

print(f"✅ Đã tạo hoặc cập nhật sheet '{sheet_name}' thành công!")

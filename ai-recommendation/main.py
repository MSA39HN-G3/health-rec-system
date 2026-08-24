import pandas as pd
import numpy as np
import uvicorn

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from fastapi import FastAPI, Depends, HTTPException, Security
from fastapi.security import APIKeyHeader
from pydantic import BaseModel
from starlette import status

API_KEY_SECRET = "nhom3deptrai"
# 2. Định nghĩa tên Header mà Client bắt buộc phải gửi lên (ví dụ: X-API-KEY)
API_KEY_NAME = "X-API-KEY"
api_key_header = APIKeyHeader(name=API_KEY_NAME, auto_error=False)

# đọc data từ file
file = open("data.txt")
data_chuyen_khoa = {
    'chuyen_khoa': [],
    'mo_ta_chuyen_mon': []
}
for line in file:
    txt = line.split('|')
    data_chuyen_khoa['chuyen_khoa'].append(txt[1].strip())
    data_chuyen_khoa['mo_ta_chuyen_mon'].append(txt[0].strip())

df_chuyen_khoa = pd.DataFrame(data_chuyen_khoa)

def goi_y_chuyen_khoa(trieu_chung_benh_nhan):
    vectorizer = TfidfVectorizer()
    danh_sach_van_ban = df_chuyen_khoa['mo_ta_chuyen_mon'].tolist() + [trieu_chung_benh_nhan]
    tfidf_matrix = vectorizer.fit_transform(danh_sach_van_ban)
    do_tuong_dong = cosine_similarity(tfidf_matrix[-1], tfidf_matrix[:-1])[0]
    

    cac_vi_tri_sap_xep = np.argsort(do_tuong_dong)[::-1]
    
    # Trích xuất Top 3 kết quả hàng đầu
    top_3_ket_qua = []
    
    # Tính tổng điểm của top 3 để quy đổi ra tỷ lệ phần trăm (%) cho thân thiện với người dùng
    chuyen_khoa_da_chon = []
    for i in cac_vi_tri_sap_xep:
        vi_tri = cac_vi_tri_sap_xep[i]
        diem_goc = do_tuong_dong[vi_tri]
        khoa = df_chuyen_khoa.iloc[vi_tri]['chuyen_khoa']

        if khoa not in chuyen_khoa_da_chon and diem_goc > 0.1:
            chuyen_khoa_da_chon.append(khoa)
            top_3_ket_qua.append({
                "Chuyen_Khoa": df_chuyen_khoa.iloc[vi_tri]['chuyen_khoa'],
                "Do_Chinh_Xac": round(do_tuong_dong[vi_tri], 2),
            })
        if len(top_3_ket_qua) == 3:
            break
    return top_3_ket_qua

    # vi_tri_phu_hop_nhat = do_tuong_dong.argmax()
    # return {
    #     "Chuyen_Khoa": df_chuyen_khoa.iloc[vi_tri_phu_hop_nhat]['chuyen_khoa'],
    #     "Do_Chinh_Xac": round(do_tuong_dong[vi_tri_phu_hop_nhat], 2)
    # }

# Khởi tạo ứng dụng FastAPI
app = FastAPI()

def get_api_key(api_key: str = Security(api_key_header)):
    if api_key == API_KEY_SECRET:
        return api_key
    # Nếu sai hoặc thiếu key, ném ra lỗi 403 Forbidden
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail="API Key không hợp lệ hoặc bị thiếu!"
    )

class ReqBody(BaseModel):
    trieu_chung: str

@app.get("/ppr501.22/")
def greeting():
    return {"message": "Chào mừng bạn đến với API Server!"}

@app.post("/ppr501.22/recommend", dependencies=[Depends(get_api_key)])
def recommend(reqBody: ReqBody):
    print (reqBody)
    ket_qua = goi_y_chuyen_khoa(reqBody.trieu_chung)
    return ket_qua;
    # if ket_qua['Do_Chinh_Xac'] < 0.01:
    #     return {"status": "false", "chuyen_khoa": None, "point": 0}
    # else:
    #     return {"status": "true", "chuyen_khoa": ket_qua['Chuyen_Khoa'].strip(), "point": ket_qua['Do_Chinh_Xac']}

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8080, reload=True)
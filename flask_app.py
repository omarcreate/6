from flask import Flask, request, jsonify
from flask_cors import CORS
import requests

app = Flask(__name__)
# تفعيل CORS للسماح للموقع المحلي بالاتصال بالسيرفر بدون قيود
CORS(app)

IMGBB_API_KEY = "6a825e1e8521eff83622a9412abf261b"
SERPAPI_API_KEY = "d5545b36f64268b43d10954c8fd820d6d4c3bef54b830533c3c2fb78d4645b87"

@app.route('/search-image', methods=['POST', 'GET'])
def search_image():
    if request.method == 'GET':
        return "السيرفر شغال وزي الفل يا هندسة! ارجع للموقع وارفع الصورة.", 200

    if 'image' not in request.files:
        return jsonify({"error": "مفيش صورة وصلت"}), 400
    
    file = request.files['image']
    
    try:
        # رفع الصورة على ImgBB
        imgbb_url = "https://api.imgbb.com/1/upload"
        
        # تحسين طريقة إرسال الملف لضمان إرسال الاسم والصيغة بشكل صحيح
        files = {
            "image": (file.filename, file.stream, file.mimetype)
        }
        
        upload_res = requests.post(imgbb_url, params={"key": IMGBB_API_KEY}, files=files)
        upload_json = upload_res.json()
        
        if "data" not in upload_json:
            return jsonify({"error": "مشكلة في رفع الصورة على ImgBB", "details": upload_json}), 500
            
        image_public_url = upload_json["data"]["url"]
        
        # إرسال الرابط لـ SerpApi للبحث عبر Google Lens
        serp_params = {
            "engine": "google_lens",
            "url": image_public_url,
            "api_key": SERPAPI_API_KEY,
            "hl": "ar"
        }
        
        serp_res = requests.get("https://serpapi.com/search", params=serp_params)
        serp_data = serp_res.json()
        
        if "error" in serp_data:
            return jsonify({"error": f"رسالة من API البحث: {serp_data['error']}", "image_url": image_public_url}), 500
            
        visual_matches = serp_data.get("visual_matches", [])
        
        if not visual_matches:
            return jsonify({"error": "جوجل ملقاش كروت مشابهة للصورة.", "image_url": image_public_url}), 404
            
        matches = []
        for match in visual_matches[:5]:
            # محاولة سحب الصورة الأصلية بأعلى جودة
            full_res_image = match.get("original", match.get("image", match.get("thumbnail", image_public_url)))
            
            matches.append({
                "title": match.get("title", "نتيجة مطابقة"),
                "link": match.get("link", "#"),
                "thumbnail": match.get("thumbnail", image_public_url),
                "full_image": full_res_image
            })
            
        return jsonify({"status": "success", "matches": matches, "image_url": image_public_url}), 200
        
    except Exception as e:
        return jsonify({"error": f"خطأ فني داخلي في السيرفر: {str(e)}"}), 500

if __name__ == '__main__':
    app.run(debug=True)
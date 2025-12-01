import streamlit as st
import pandas as pd
import qrcode
from io import BytesIO
from web3 import Web3
from datetime import datetime
import socket
import os
import hashlib
from PIL import Image, ImageOps

CONTRACT_ADDRESS = "0x99461C79044eed7C910fBeFf0347D981Ea7d1b02"

CONTRACT_ABI = [
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "_subjectId",
				"type": "string"
			},
			{
				"internalType": "string",
				"name": "_studentId",
				"type": "string"
			},
			{
				"internalType": "string",
				"name": "_name",
				"type": "string"
			},
			{
				"internalType": "string",
				"name": "_imageHash",
				"type": "string"
			}
		],
		"name": "checkIn",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "_subjectId",
				"type": "string"
			}
		],
		"name": "resetSubject",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "_subjectId",
				"type": "string"
			},
			{
				"internalType": "bool",
				"name": "_isOpen",
				"type": "bool"
			}
		],
		"name": "setClassStatus",
		"outputs": [],
		"stateMutability": "nonpayable",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			}
		],
		"name": "classStatus",
		"outputs": [
			{
				"internalType": "bool",
				"name": "",
				"type": "bool"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [],
		"name": "getAllSubjects",
		"outputs": [
			{
				"internalType": "string[]",
				"name": "",
				"type": "string[]"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "_subjectId",
				"type": "string"
			}
		],
		"name": "getRecordsBySubject",
		"outputs": [
			{
				"components": [
					{
						"internalType": "string",
						"name": "subjectId",
						"type": "string"
					},
					{
						"internalType": "string",
						"name": "studentId",
						"type": "string"
					},
					{
						"internalType": "string",
						"name": "name",
						"type": "string"
					},
					{
						"internalType": "string",
						"name": "imageHash",
						"type": "string"
					},
					{
						"internalType": "uint256",
						"name": "timestamp",
						"type": "uint256"
					}
				],
				"internalType": "struct AttendanceSystem.StudentRecord[]",
				"name": "",
				"type": "tuple[]"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "_subjectId",
				"type": "string"
			},
			{
				"internalType": "string",
				"name": "_studentId",
				"type": "string"
			}
		],
		"name": "getScore",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			},
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			}
		],
		"name": "lastCheckInTime",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			},
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			}
		],
		"name": "studentScores",
		"outputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"stateMutability": "view",
		"type": "function"
	},
	{
		"inputs": [
			{
				"internalType": "uint256",
				"name": "",
				"type": "uint256"
			}
		],
		"name": "subjectList",
		"outputs": [
			{
				"internalType": "string",
				"name": "",
				"type": "string"
			}
		],
		"stateMutability": "view",
		"type": "function"
	}
]
# เทสเน็ต
GANACHE_URL = "http://127.0.0.1:7545"

try:
    w3 = Web3(Web3.HTTPProvider(GANACHE_URL))
    w3.eth.default_account = w3.eth.accounts[0]
    contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)
except:
    st.error("❌ เชื่อมต่อ Ganache ไม่ได้!")
    st.stop()

if not os.path.exists("student_photos"):
    os.makedirs("student_photos")

def get_local_ip():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        IP = s.getsockname()[0]
    except:
        IP = '127.0.0.1'
    finally:
        s.close()
    return IP

def process_image(uploaded_file):
    image = Image.open(uploaded_file)
   
    image = ImageOps.exif_transpose(image)
    
    if image.mode != "RGB":
        image = image.convert("RGB")

    target_size = (450, 450)
    image = ImageOps.fit(image, target_size, method=Image.Resampling.LANCZOS, centering=(0.5, 0.5))
   
    img_byte_arr = BytesIO()
    image.save(img_byte_arr, format='JPEG', quality=90)
    return img_byte_arr.getvalue()

st.set_page_config(page_title="ClassChain Final", layout="wide")

if 'admin_logged_in' not in st.session_state:
    st.session_state.admin_logged_in = False

tab_student, tab_teacher = st.tabs(["🎓 นักเรียน (Check-in)", "👨‍🏫 อาจารย์ (Management)"])

with tab_student:
    st.header("📝 ลงชื่อเข้าเรียน")
   
    try:
        subject_options = contract.functions.getAllSubjects().call()
        active_subjects = [s for s in subject_options if contract.functions.classStatus(s).call()]
       
        if not active_subjects:
            st.warning("⚠️ ยังไม่มีวิชาเปิดสอน")
            selected_subject = None
        else:
            selected_subject = st.selectbox("📚 เลือกวิชา", active_subjects)
    except:
        selected_subject = None

    with st.form("student_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1: std_id = st.text_input("🆔 รหัสนักเรียน")
        with col2: name = st.text_input("👤 ชื่อ-นามสกุล")
        uploaded_file = st.file_uploader("📸 รูปยืนยันตัวตน", type=['jpg', 'png', 'jpeg'])

        submitted = st.form_submit_button("🚀 ยืนยันการมาเรียน")
       
        if submitted:
            if selected_subject and name and std_id and uploaded_file:
                try:
                    processed_img_bytes = process_image(uploaded_file)
                    image_hash = hashlib.sha256(processed_img_bytes).hexdigest()
                   
                    file_ext = "jpg"
                    path = f"student_photos/{selected_subject}_{std_id}_{image_hash[:8]}.{file_ext}"
                    with open(path, "wb") as f:
                        f.write(processed_img_bytes)

                    tx_hash_bytes = contract.functions.checkIn(selected_subject, std_id, name, image_hash).transact()
                    tx_hash_str = tx_hash_bytes.hex()
                   
                    w3.eth.wait_for_transaction_receipt(tx_hash_bytes)
                   
                    st.success(f"✅ บันทึกสำเร็จ!")
                    st.balloons()
                   
                    st.divider()
                    st.caption("🧾 Transaction Hash (สำหรับตรวจสอบ):")
                    st.code(tx_hash_str, language="text")

                except Exception as e:
                    if "24 hours" in str(e):
                        st.error("⛔ เช็คชื่อไปแล้ว (รอ 24 ชม.)")
                    else:
                        st.error(f"Error: {e}")
            else:
                st.warning("กรอกข้อมูลให้ครบ")

with tab_teacher:
    st.header("⚙️ ระบบจัดการรายวิชา")
   
    if not st.session_state.admin_logged_in:
        # --- หน้า Login ---
        st.info("กรุณาเข้าสู่ระบบเพื่อจัดการข้อมูล")
        col_login1, col_login2 = st.columns([1, 2])
       
        with col_login1:
            password_input = st.text_input("🔑 รหัสผ่านอาจารย์", type="password")
           
            if st.button("เข้าสู่ระบบ"):
                if password_input == "admin123":
                    st.session_state.admin_logged_in = True
                    st.success("Login สำเร็จ!")
                    st.rerun()
                else:
                    st.error("❌ รหัสผ่านไม่ถูกต้อง")
   
    else:
        if st.button("🔒 ออกจากระบบ"):
            st.session_state.admin_logged_in = False
            st.rerun()
           
        st.divider()
        c_ctrl, c_view = st.columns([1, 3])
       
        with c_ctrl:
            st.subheader("Control Panel")
            target_subject = st.text_input("รหัสวิชา", value="CSC101").upper()
           
            try:
                is_open = contract.functions.classStatus(target_subject).call()
                st.write(f"สถานะ: {'🟢 เปิด' if is_open else '🔴 ปิด'}")
            except: pass

            b1, b2 = st.columns(2)
            if b1.button("🟢 เปิด"):
                contract.functions.setClassStatus(target_subject, True).transact()
                st.rerun()
            if b2.button("🔴 ปิด"):
                contract.functions.setClassStatus(target_subject, False).transact()
                st.rerun()
               
            st.write("")
            if st.button("🗑️ Reset วิชานี้"):
                contract.functions.resetSubject(target_subject).transact()
                st.success("Success")
                st.rerun()

            st.divider()
            st.subheader("📲 QR ทางเข้า")
            ip = get_local_ip()
            url = f"http://{ip}:8501"
            qr = qrcode.make(url)
            buf = BytesIO()
            qr.save(buf)
            st.image(buf, width=200)
            st.code(url)

        with c_view:
            st.subheader(f"📸 Gallery: {target_subject}")
            if st.button("🔄 รีเฟรช"):
                st.rerun()
           
            try:
                records = contract.functions.getRecordsBySubject(target_subject).call()
                if records:
                    st.success(f"จำนวน: {len(records)} คน")
                   
                    cols = st.columns(3)
                   
                    for index, r in enumerate(records):
                        col = cols[index % 3]
                        std_id = r[1]
                        name = r[2]
                        img_hash = r[3]
                        timestamp = r[4]
                       
                        dt_str = datetime.fromtimestamp(timestamp).strftime("%d/%m %H:%M")
                       
                        with col:
                            with st.container(border=True):
                                found_path = None
                                for f in os.listdir("student_photos"):
                                    if img_hash[:8] in f and target_subject in f:
                                        found_path = f"student_photos/{f}"
                                        break
                               
                                if found_path:
                                    st.image(found_path, use_container_width=True)
                                else:
                                    st.warning("No Image")
                               
                                st.markdown(f"**{name}**")
                                st.caption(f"🆔 {std_id}")
                                st.caption(f"⏰ {dt_str}")
                               
                                try:
                                    score = contract.functions.getScore(target_subject, std_id).call()
                                    st.metric("คะแนน", f"{score}")
                                except: pass
                else:
                    st.info("ไม่มีข้อมูล")
            except Exception as e:
                st.error(f"Error: {e}")
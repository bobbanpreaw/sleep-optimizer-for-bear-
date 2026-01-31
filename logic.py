from datetime import datetime, timedelta

# --- Configuration ---
CYCLE_DURATION = 90  # 1 รอบการนอน = 90 นาที
FALL_ASLEEP_TIME = 15  # เผื่อเวลาหลับ 15 นาที

def calculate_sleep_cycles(target_wakeup_time: str):
    """
    คำนวณเวลาเข้านอนถอยหลังจากเวลาตื่น โดยอิงตามรอบการนอน
    """
    try:
        # ตรวจสอบรูปแบบเวลา HH:MM
        wakeup_dt = datetime.strptime(target_wakeup_time, "%H:%M")
        recommendations = []
        
        # คำนวณถอยหลัง 6, 5, และ 4 รอบ
        for cycles in [6, 5, 4]:
            total_minutes = (cycles * CYCLE_DURATION) + FALL_ASLEEP_TIME
            bedtime = wakeup_dt - timedelta(minutes=total_minutes)
            
            recommendations.append({
                "cycles": cycles,
                "bedtime": bedtime.strftime("%H:%M"),
                "hours": (cycles * 90) / 60
            })
        
        return recommendations
    except ValueError:
        return {"error": "รูปแบบเวลาไม่ถูกต้อง กรุณาใช้ HH:MM"}
    except Exception as e:
        return {"error": str(e)}
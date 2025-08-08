import ray
import time
import random
import logging

# Cấu hình logging để hiện trong console và Ray Dashboard logs
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("ray_test")

try:
    # Kết nối đến Ray cluster đang chạy sẵn
    ray.init(address="127.0.0.1:6380", log_to_driver=True)
    logger.info("🔗 Kết nối thành công đến Ray cluster tại 127.0.0.1:6380")
except Exception as e:
    logger.error("❌ Không kết nối được tới Ray cluster tại 127.0.0.1:6380")
    logger.error("➡️ Hãy chắc chắn bạn đã chạy: ray start --head --port=6380")
    raise e

# Hàm xử lý song song
@ray.remote
def process_task(task_id):
    logger.info(f"[Task {task_id}] 🟡 Bắt đầu xử lý")
    sleep_time = random.uniform(0.5, 2.0)
    time.sleep(sleep_time)
    logger.info(f"[Task {task_id}] ✅ Hoàn tất sau {sleep_time:.2f} giây")
    return f"Kết quả của task {task_id}"

def main():
    logger.info("🚀 Gửi 10 task song song đến Ray...")

    result_refs = [process_task.remote(i) for i in range(10)]

    logger.info("⏳ Đang chờ kết quả từ các task...")
    results = ray.get(result_refs)

    logger.info("🎯 Kết quả từ Ray:")
    for res in results:
        logger.info(res)

    logger.info("🏁 Tất cả task đã hoàn thành!")

if __name__ == "__main__":
    main()

import ray
import time
import random
import logging
import sys
from fastapi import FastAPI
from contextlib import asynccontextmanager

# Cấu hình logger để log ra stdout (hữu ích cho Docker)
logger = logging.getLogger("ray_test")
logger.setLevel(logging.INFO)

# if not logger.handlers:
#     handler = logging.StreamHandler(sys.stdout)
#     formatter = logging.Formatter("[%(asctime)s] [%(levelname)s] %(message)s")
#     handler.setFormatter(formatter)
#     logger.addHandler(handler)

# Lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Kết nối đến Ray cluster
    ray.init(address="ray://host.docker.internal:10001", ignore_reinit_error=True, log_to_driver=True)
    logger.info("🚀 Đã kết nối đến Ray cluster")
    yield
    # Shutdown: Ngắt kết nối Ray
    ray.shutdown()
    logger.info("🛑 Đã ngắt kết nối Ray")

# Khởi tạo FastAPI với lifespan
app = FastAPI(lifespan=lifespan)

# Hàm xử lý song song
@ray.remote
def process_task(task_id):
    logger.info(f"[Task {task_id}] 🟡 Bắt đầu xử lý")
    sleep_time = random.uniform(0.5, 2.0)
    time.sleep(sleep_time)
    logger.info(f"[Task {task_id}] ✅ Hoàn tất sau {sleep_time:.2f} giây")
    return f"Kết quả của task {task_id}"

# Endpoint để chạy các task
@app.get("/run-tasks")
async def run_tasks():
    logger.info("🚀 Gửi 10 task song song đến Ray...")
    result_refs = [process_task.remote(i) for i in range(10)]
    logger.info("⏳ Đang chờ kết quả từ các task...")
    results = ray.get(result_refs)
    logger.info("🎯 Kết quả từ Ray:")
    for res in results:
        logger.info(res)
    logger.info("🏁 Tất cả task đã hoàn thành!")
    return {"status": "Tasks completed", "results": results}

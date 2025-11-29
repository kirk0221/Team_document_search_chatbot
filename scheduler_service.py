from apscheduler.schedulers.background import BackgroundScheduler
from config import UPDATE_INTERVAL_HOURS

class SchedulerService:
    def __init__(self, vector_service):
        self.vector_service = vector_service
        self.scheduler = BackgroundScheduler()
        
    def start(self):
        """스케줄러를 시작합니다."""
        self.scheduler.add_job(
            self.vector_service.update_vector_store,
            "interval", 
            hours=UPDATE_INTERVAL_HOURS
        )
        self.scheduler.start()
        print(f"스케줄러 시작됨 - {UPDATE_INTERVAL_HOURS}시간마다 데이터 갱신")
        
    def stop(self):
        """스케줄러를 중지합니다."""
        if self.scheduler.running:
            self.scheduler.shutdown()
            print("스케줄러 중지됨")
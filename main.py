from abc import ABC, abstractmethod
import logging

logging.basicConfig(
    filename="iot_system.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code, device_name, operating_hours):
        self.device_code = device_code
        self.device_name = device_name
        self.__operating_hours = operating_hours

    @property
    def operating_hours(self):
        return self.__operating_hours

    @staticmethod
    def validate_device_code(device_code):
        if len(device_code) != 10:
            return False

        if not device_code[0].isalpha():
            return False

        return True

    @classmethod
    def update_maintenance_cost(cls, new_cost):
        cls.base_maintenance_cost = new_cost

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError(
                "[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống."
            )

        return self.operating_hours + other.operating_hours

    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError(
                "[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống."
            )

        return self.operating_hours < other.operating_hours


class ThermalSensor(BaseDevice):
    def __init__(
        self,
        device_code,
        device_name,
        operating_hours,
        current_temperature,
        safety_threshold
    ):
        super().__init__(
            device_code,
            device_name,
            operating_hours
        )

        self.current_temperature = current_temperature
        self.safety_threshold = safety_threshold

    def track_performance(self):
        return self.safety_threshold - self.current_temperature

    def run_diagnostic(self):
        if self.current_temperature > self.safety_threshold:
            return (
                f"Nguy hiểm: Vượt ngưỡng nhiệt! "
                f"(Nhiệt độ hiện tại: {self.current_temperature} độ C / "
                f"Ngưỡng an toàn: {self.safety_threshold} độ C)"
            )

        return "Nhiệt độ ổn định."


class ProductionRobot(ThermalSensor):
    def __init__(
        self,
        device_code,
        device_name,
        operating_hours,
        completed_products,
        current_temperature=30,
        safety_threshold=80
    ):
        super().__init__(
            device_code,
            device_name,
            operating_hours,
            current_temperature,
            safety_threshold
        )

        self.completed_products = completed_products

    def track_performance(self):
        if self.operating_hours == 0:
            return 0

        return round(
            (self.completed_products / self.operating_hours) / 50 * 100,
            2
        )

    def run_diagnostic(self):
        if self.completed_products > 10000:
            return "Cảnh báo bảo dưỡng: Sản lượng vượt 10,000 sản phẩm."

        return "Robot hoạt động bình thường."


class HybridSmartActuator(ProductionRobot):
    def __init__(
        self,
        device_code,
        device_name,
        operating_hours,
        completed_products,
        current_temperature,
        safety_threshold
    ):
        super().__init__(
            device_code,
            device_name,
            operating_hours,
            completed_products,
            current_temperature,
            safety_threshold
        )


class MQTTEngineGateway:
    def process_stream(self, device):
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(
            f"Dữ liệu của thiết bị {device.device_code} đã được đóng gói và xuất chuỗi luồng thành công."
        )


class ERPReportGateway:
    def process_stream(self, device):
        print("[ERP Gateway]: Đồng bộ dữ liệu thành công.")
        print(
            f"Dữ liệu thiết bị {device.device_code} đã được ghi nhận vào ERP."
        )


def export_telemetry_data(data_gateway, device_object):
    if not hasattr(data_gateway, "process_stream"):
        raise AttributeError(
            "[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích."
        )

    data_gateway.process_stream(device_object)


def normalize_name(name):
    return " ".join(name.strip().upper().split())


devices_list = []
current_device = None

while True:
    print("\n===== RIKKEI SMART FACTORY IOT SIMULATOR =====")
    print("1. Đăng ký thiết bị")
    print("2. Xem thông tin thiết bị")
    print("3. Check-in giờ vận hành")
    print("4. Chẩn đoán thiết bị")
    print("5. So sánh & cộng giờ chạy")
    print("6. Xuất dữ liệu")
    print("7. Thoát")

    choice = input("Chọn chức năng (1-7): ")

    if choice == "1":
        print("\n--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")

        print("1. Robot")
        print("2. Sensor")
        print("3. Hybrid")

        device_type = input("Chọn phân loại thiết bị (1-3): ")

        code = input("Nhập mã thiết bị 10 ký tự: ")

        if not BaseDevice.validate_device_code(code):
            print(
                "[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định."
            )
            continue

        name = input("Nhập tên thiết bị: ")

        name = normalize_name(name)

        if device_type == "1":
            current_device = ProductionRobot(
                code,
                name,
                100,
                5000
            )

            print("[Thành công]: Đăng ký Robot sản xuất thành công!")

        elif device_type == "2":
            current_device = ThermalSensor(
                code,
                name,
                100,
                35.5,
                80
            )

            print("[Thành công]: Đăng ký Thermal Sensor thành công!")

        elif device_type == "3":
            current_device = HybridSmartActuator(
                code,
                name,
                120,
                6500,
                35.5,
                80
            )

            print("[Thành công]: Đăng ký Hybrid Smart Actuator thành công!")

        else:
            continue

        devices_list.append(current_device)

        print("Tên thiết bị:", current_device.device_name)

        logging.info("Create device")

    elif choice == "2":
        if current_device is None:
            print(
                "[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động."
            )
            continue

        print("\n--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")

        print("Loại:", type(current_device).__name__)

        print("Nhà máy:", current_device.factory_name)

        print("Mã:", current_device.device_code)

        print("Tên:", current_device.device_name)

        print("Số giờ vận hành:", current_device.operating_hours)

        if hasattr(current_device, "completed_products"):
            print("Sản phẩm hoàn thành:", current_device.completed_products)

        if hasattr(current_device, "current_temperature"):
            print("Nhiệt độ:", current_device.current_temperature)

        mro_list = []

        for cls in current_device.__class__.__mro__:
            mro_list.append(cls.__name__)

        print("[Hệ thống MRO]:", " -> ".join(mro_list))

    elif choice == "3":
        if current_device is None:
            print(
                "[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động."
            )
            continue

        try:
            hours = float(input("Nhập số giờ chạy mới phát sinh: "))

            if hours <= 0:
                raise ValueError

            if hasattr(current_device, "_BaseDevice__operating_hours"):
                current_device._BaseDevice__operating_hours += hours

            if hasattr(current_device, "completed_products"):
                product = int(
                    input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ")
                )

                if product <= 0:
                    raise ValueError

                current_device.completed_products += product

            print("[Thành công]: Đã cập nhật số liệu vận hành.")

            print(
                "Tổng số giờ chạy tích lũy:",
                current_device.operating_hours
            )

            print(
                "Chỉ số hiệu suất:",
                current_device.track_performance()
            )

        except:
            print(
                "[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0."
            )

    elif choice == "4":
        if current_device is None:
            print(
                "[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động."
            )
            continue

        print("\n--- QUY TRÌNH TỰ CHẨN ĐOÁN ---")

        print(current_device.run_diagnostic())

        print(
            "Định mức chi phí bảo trì:",
            f"{BaseDevice.base_maintenance_cost:,}",
            "VND"
        )

    elif choice == "5":
        if len(devices_list) < 2:
            print("Cần ít nhất 2 thiết bị.")
            continue

        try:
            device_a = devices_list[0]

            device_b = devices_list[1]

            if device_a < device_b:
                print(
                    "[Kết quả So sánh (__lt__)]: Hao mòn của thiết bị A ÍT HƠN thiết bị B."
                )

            else:
                print(
                    "[Kết quả So sánh (__lt__)]: Hao mòn của thiết bị A NHIỀU HƠN hoặc bằng thiết bị B."
                )

            print(
                "[Kết quả Tổng hợp (__add__)]:",
                device_a + device_b,
                "giờ"
            )

        except Exception as e:
            print(e)

    elif choice == "6":
        if current_device is None:
            print(
                "[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động."
            )
            continue

        print("1. MQTT")
        print("2. ERP")

        gateway_choice = input("Chọn cổng kết nối ngoại vi (1-2): ")

        try:
            if gateway_choice == "1":
                gateway = MQTTEngineGateway()

            elif gateway_choice == "2":
                gateway = ERPReportGateway()

            else:
                gateway = "invalid"

            export_telemetry_data(
                gateway,
                current_device
            )

        except Exception as e:
            print(e)

    elif choice == "7":
        print(
            "Cảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!"
        )
        break

    else:
        print(
            "[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7."
        )
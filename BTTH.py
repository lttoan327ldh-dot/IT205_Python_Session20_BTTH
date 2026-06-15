import logging
import sys
import unittest

# CẤU HÌNH HỆ THỐNG GHI LOG
logging.basicConfig(
    filename="arena_tickets.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8"
)

# MOCK DATA - DỮ LIỆU KHỞI TẠO BAN ĐẦU
ticket_db = [
    {"ticket_id": "T01", "buyer_name": "Nguyen Van A", "price": 500.0, "status": "Booked", "seat": ("A", 1)},
    {"ticket_id": "T02", "buyer_name": "Tran Thi B", "price": 300.0, "status": "Cancelled", "seat": ("B", 5)},
    {"ticket_id": "T03", "buyer_name": "Le Van C", "price": 500.0, "status": "Booked", "seat": ("A", 2)}
]

# HÀM PHỤ TRỢ (HELPER FUNCTIONS)

def find_ticket_by_id(tickets: list, ticket_id: str):
    """
    Tìm kiếm vé trong cơ sở dữ liệu dựa theo mã vé.

    Args:
        tickets (list): Danh sách chứa các dictionary thông tin vé.
        ticket_id (str): Mã vé cần tìm.

    Returns:
        dict: Khối dữ liệu của vé nếu tìm thấy, ngược lại trả về None.
    """
    search_id = ticket_id.strip().upper()
    for ticket in tickets:
        if ticket.get("ticket_id", "").upper() == search_id:
            return ticket
    return None


def calculate_total_revenue(ticket_list: list) -> float:
    """
    Tính toán tổng doanh thu hợp lệ thu được từ các vé có trạng thái Booked.

    Lưu ý: Loại bỏ hoàn toàn các vé có trạng thái Cancelled.

    Args:
        ticket_list (list): Danh sách chứa các dictionary thông tin vé.

    Returns:
        float: Tổng giá trị tiền vé hợp lệ.
    """
    total = 0.0
    for ticket in ticket_list:
        if ticket["status"] == "Booked":
            total += float(ticket["price"])
    return total


# CÁC HÀM NGHIỆP VỤ CHÍNH (BUSINESS LOGIC)

def display_tickets(tickets: list) -> None:
    """Hiển thị toàn bộ danh sách vé đã bán ra màn hình dưới dạng bảng."""
    print("\n--- DANH SÁCH VÉ ---")
    if not tickets:
        print("Hiện chưa có vé nào trong hệ thống.")
        logging.info("User viewed ticket list (Empty).")
        return

    print(f"{'Mã Vé':<6} | {'Tên Khách Hàng':<15} | {'Giá Vé':<7} | {'Chỗ Ngồi':<8} | Trạng Thái")
    print("-" * 60)
    
    try:
        for t in tickets:
            t_id = t["ticket_id"]
            name = t["buyer_name"]
            price = t["price"]
            status = t["status"]
            # Truy xuất phần tử Tuple bọc trong key seat
            seat_info = t["seat"]
            seat_str = f"{seat_info[0]}-{seat_info[1]}"
            
            status_display = "Cancelled [ĐÃ HỦY]" if status == "Cancelled" else status
            print(f"{t_id:<6} | {name:<15} | {price:<7.1f} | {seat_str:<8} | {status_display}")
            
        print("-" * 60)
        logging.info("User viewed ticket list.")
        
    except KeyError as e:
        print("Lỗi: Một vé đang bị thiếu dữ liệu, vui lòng kiểm tra lại.")
        print("-" * 60)
        logging.error(f"Missing key while displaying ticket: {str(e)}")


def book_ticket(tickets: list) -> None:
    """Thực hiện quy trình đặt và đăng ký một vé xem giải đấu mới."""
    print("\n--- ĐẶT VÉ MỚI ---")
    ticket_id = input("Nhập mã vé: ").strip().upper()
    
    if not ticket_id:
        print("Mã vé không được phép bỏ trống.")
        return

    if find_ticket_by_id(tickets, ticket_id):
        print(f"Lỗi: Mã vé {ticket_id} đã tồn tại.")
        logging.warning(f"Duplicate ticket ID entered: {ticket_id}")
        return

    buyer_name = input("Nhập tên khách hàng: ").strip().title()
    
    # Bẫy lỗi nhập giá vé
    while True:
        try:
            price_str = input("Nhập giá vé: ").strip()
            price = float(price_str)
            if price <= 0:
                print("Giá vé phải lớn hơn 0. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Giá vé phải là số. Vui lòng nhập lại.")
            logging.warning("Invalid price input while booking ticket")

    seat_area = input("Nhập khu vực ghế: ").strip().upper()
    
    # Bẫy lỗi nhập số ghế
    while True:
        try:
            seat_num_str = input("Nhập số ghế: ").strip()
            seat_num = int(seat_num_str)
            if seat_num <= 0:
                print("Số ghế phải lớn hơn 0. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Số ghế phải là số nguyên. Vui lòng nhập lại.")

    # Đóng gói dữ liệu thành dạng Tuple theo yêu cầu kiến trúc
    seat_tuple = (seat_area, seat_num)

    new_ticket = {
        "ticket_id": ticket_id,
        "buyer_name": buyer_name,
        "price": price,
        "status": "Booked",
        "seat": seat_tuple
    }
    tickets.append(new_ticket)
    print(f"\nThành công: Đã đặt vé {ticket_id} cho khách hàng {buyer_name}.")
    logging.info(f"Booked new ticket {ticket_id} for {buyer_name}")


def change_seat(tickets: list) -> None:
    """Thay đổi tọa độ khu vực chỗ ngồi của một vé dựa trên mã ID cung cấp."""
    print("\n--- ĐỔI CHỖ NGỒI ---")
    ticket_id = input("Nhập mã vé cần đổi chỗ: ")
    ticket = find_ticket_by_id(tickets, ticket_id)

    if not ticket:
        print(f"Không tìm thấy vé mang mã {ticket_id.strip().upper()}.")
        logging.warning(f"Change seat failed - Ticket {ticket_id.strip().upper()} not found")
        return

    new_row = input("Nhập khu vực ghế mới: ").strip().upper()
    
    while True:
        try:
            new_num_str = input("Nhập số ghế mới: ").strip()
            new_num = int(new_num_str)
            if new_num <= 0:
                print("Số ghế phải lớn hơn 0. Vui lòng nhập lại.")
                continue
            break
        except ValueError:
            print("Số ghế phải là số nguyên. Vui lòng nhập lại.")

    # Sửa lỗi can thiệp trực tiếp phần tử Tuple bằng cách khởi tạo ghi đè bộ Tuple mới
    ticket["seat"] = (new_row, new_num)
    print(f"\nThành công: Đã đổi chỗ vé {ticket['ticket_id']} sang {new_row}-{new_num}.")
    logging.info(f"Seat changed for ticket {ticket['ticket_id']} to {new_row}-{new_num}")


def cancel_ticket(tickets: list) -> None:
    """Hủy trạng thái hiệu lực của vé xem giải đấu sang trạng thái Cancelled."""
    print("\n--- HỦY VÉ ---")
    ticket_id = input("Nhập mã vé cần hủy: ")
    ticket = find_ticket_by_id(tickets, ticket_id)

    if not ticket:
        print(f"Không tìm thấy vé mang mã {ticket_id.strip().upper()}.")
        logging.warning(f"Cancel ticket failed - Ticket {ticket_id.strip().upper()} not found")
        return

    if ticket["status"] == "Cancelled":
        print(f"Vé {ticket['ticket_id']} đã ở trạng thái Cancelled trước đó.")
        return

    ticket["status"] = "Cancelled"
    print(f"\nThành công: Vé {ticket['ticket_id']} đã được hủy.")
    logging.warning(f"Ticket {ticket['ticket_id']} has been cancelled.")


def calculate_revenue(tickets: list) -> None:
    """Xuất báo cáo thống kê định lượng doanh thu bán vé thực tế thu về."""
    print("\n--- BÁO CÁO DOANH THU ---")
    
    booked_count = sum(1 for t in tickets if t.get("status") == "Booked")
    cancelled_count = sum(1 for t in tickets if t.get("status") == "Cancelled")
    
    try:
        # Sửa lỗi logic hệ thống cũ bằng cách ủy quyền tính toán cho hàm độc lập đã debug sàng lọc
        valid_revenue = calculate_total_revenue(tickets)
        print(f"Tổng số vé đã đặt: {booked_count}")
        print(f"Tổng số vé đã hủy: {cancelled_count}")
        print(f"Tổng doanh thu hợp lệ: {valid_revenue:,.1f}")
        logging.info(f"Revenue report generated. Total: {valid_revenue}")
        
    except KeyError as e:
        print("Lỗi: Một vé đang bị thiếu dữ liệu doanh thu.")
        print("Tổng doanh thu hợp lệ: 0.0")
        logging.error(f"Missing key while calculating revenue: {str(e)}")


# VÒNG LẶP ĐIỀU HƯỚNG TRUNG TÂM HỆ THỐNG

def main_menu():
    """Điều hướng hiển thị và xử lý vòng lặp lựa chọn tính năng chính."""
    while True:
        print("\n=== HỆ THỐNG QUẢN LÝ VÉ RIKKEI ESPORTS ===")
        print("1. Xem danh sách vé đã bán")
        print("2. Đặt vé mới")
        print("3. Đổi chỗ ngồi (Cập nhật vé)")
        print("4. Hủy vé")
        print("5. Báo cáo doanh thu")
        print("6. Chạy các bài viết kịch bản tự động (Unit Test)")
        print("7. Thoát chương trình")
        print("========================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()
        
        if choice == "1":
            display_tickets(ticket_db)
        elif choice == "2":
            book_ticket(ticket_db)
        elif choice == "3":
            change_seat(ticket_db)
        elif choice == "4":
            cancel_ticket(ticket_db)
        elif choice == "5":
            calculate_revenue(ticket_db)
        elif choice == "6":
            print("\n--- ĐANG KHỞI CHẠY UNIT TEST BẢO VỆ LOGIC ---")
            suite = unittest.TestLoader().loadTestsFromTestCase(TestTicketingRevenue)
            unittest.TextTestRunner(verbosity=2).run(suite)
        elif choice == "7":
            print("Cảm ơn bạn đã sử dụng hệ thống quản lý vé Rikkei Esports.")
            logging.info("Ticket management system closed.")
            sys.exit()
        else:
            print("Lựa chọn nằm ngoài phạm vi hỗ trợ! Vui lòng chọn lại từ 1 đến 7.")


# LỚP KIỂM THỬ TỰ ĐỘNG BẢO VỆ LOGIC TIỀN TỆ (UNIT TEST)

class TestTicketingRevenue(unittest.TestCase):
    """Bộ kịch bản kiểm thử kiểm tra thuật toán cộng dồn doanh số bán vé giải đấu."""

    def test_mixed_status_revenue(self):
        """Kiểm thử danh sách có cả vé Booked và Cancelled: Phải tính chính xác tổng tiền vé Booked."""
        sample_data = [
            {"ticket_id": "T01", "price": 500.0, "status": "Booked"},
            {"ticket_id": "T02", "price": 300.0, "status": "Cancelled"},
            {"ticket_id": "T03", "price": 450.0, "status": "Booked"}
        ]
        revenue = calculate_total_revenue(sample_data)
        self.assertEqual(revenue, 950.0, "Sai sót: Hệ thống không lọc bỏ chính xác giá trị vé đã hủy.")

    def test_empty_database_revenue(self):
        """Kiểm thử danh sách trống []: Phải trả về chính xác giá trị 0.0."""
        empty_data = []
        revenue = calculate_total_revenue(empty_data)
        self.assertEqual(revenue, 0.0, "Sai sót: Danh sách trống phải có tổng doanh số bằng 0.0.")


if __name__ == "__main__":
    main_menu()
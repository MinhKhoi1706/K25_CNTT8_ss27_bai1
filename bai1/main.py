from abc import ABC, abstractmethod
from typing import List


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, owner_name: str, initial_balance: float = 0.0):
        if self.__class__ is BaseAccount:
            raise TypeError(
                "Không thể khởi tạo BaseAccount trực tiếp; đây là lớp trừu tượng.")
        self.account_number = account_number
        self.owner_name = " ".join(owner_name.strip().upper().split())
        self.__balance = float(initial_balance)

    @property
    def balance(self) -> float:
        return self.__balance

    def _set_balance(self, value: float):
        self.__balance = float(value)

    @abstractmethod
    def deposit(self, amount: float):
        pass

    @abstractmethod
    def withdraw(self, amount: float):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        return isinstance(account_number, str) and account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name: str):
        cls.bank_name = new_name


class SavingsAccount(BaseAccount):
    def __init__(self, account_number: str, owner_name: str, interest_rate: float = 0.05, initial_balance: float = 0.0):
        super().__init__(account_number, owner_name, initial_balance)
        self.interest_rate = float(interest_rate)

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0")
        fee = 0.02 * amount
        total = amount + fee
        if total > self.balance:
            raise ValueError("Số dư không đủ, bao gồm phí rút trước hạn")
        self._set_balance(self.balance - total)
        return fee

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        self._set_balance(self.balance + interest)
        return interest


class CreditAccount(BaseAccount):
    def __init__(self, account_number: str, owner_name: str, credit_limit: float = 20_000_000.0, initial_balance: float = 0.0):
        super().__init__(account_number, owner_name, initial_balance)
        self.credit_limit = float(credit_limit)

    def deposit(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0")
        self._set_balance(self.balance + amount)

    def withdraw(self, amount: float):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0")
        new_balance = self.balance - amount
        if new_balance < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép")
        self._set_balance(new_balance)


class DigitalPremiumMixin:
    def cashback_reward(self, amount: float) -> float:
        if amount > 5_000_000:
            reward = 0.01 * amount
            try:
                self._set_balance(self.balance + reward)
            except Exception:
                pass
            return reward
        return 0.0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    def __init__(self, account_number: str, owner_name: str, interest_rate: float = 0.05, initial_balance: float = 0.0):
        super().__init__(account_number, owner_name, interest_rate, initial_balance)


class VNPayGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(
            f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)


class ViettelMoneyGateway:
    def execute_pay(self, account: BaseAccount, amount: float):
        print(
            f"[Hệ thống ViettelMoney]: Kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)


def process_payment(payment_gateway, account: BaseAccount, amount: float):
    try:
        executor = getattr(payment_gateway, "execute_pay")
    except AttributeError:
        raise AttributeError(
            "Cổng thanh toán không hợp lệ hoặc chưa được tích hợp")
    executor(account, amount)


def format_currency(amount: float) -> str:
    return f"{amount:,.0f} VND"


def main():
    accounts: List[BaseAccount] = []
    current_account = None

    while True:
        print("===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == '1':
            print("--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            acc_type = input("Chọn loại tài khoản (1-3): ").strip()
            acc_number = input("Nhập số tài khoản 10 chữ số: ").strip()
            if not BaseAccount.validate_account_number(acc_number):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue
            owner = input("Nhập tên chủ tài khoản: ")

            try:
                if acc_type == '1':
                    rate = float(
                        input("Nhập lãi suất năm (ví dụ 0.05): ").strip())
                    acc = SavingsAccount(acc_number, owner, interest_rate=rate)
                    accounts.append(acc)
                    current_account = acc
                    print("\nMở tài khoản Tiết kiệm thành công!")
                    print(f"Chủ tài khoản: {acc.owner_name}")
                elif acc_type == '2':
                    limit = float(
                        input("Nhập hạn mức tín dụng (ví dụ 20000000): ").strip())
                    acc = CreditAccount(acc_number, owner, credit_limit=limit)
                    accounts.append(acc)
                    current_account = acc
                    print("\nMở tài khoản Tín dụng thành công!")
                    print(f"Chủ tài khoản: {acc.owner_name}")
                elif acc_type == '3':
                    rate = float(
                        input("Nhập lãi suất năm (ví dụ 0.05): ").strip())
                    acc = HybridAccount(acc_number, owner, interest_rate=rate)
                    accounts.append(acc)
                    current_account = acc
                    print("\nMở tài khoản Hybrid thành công!")
                    print(f"Chủ tài khoản: {acc.owner_name}")
                else:
                    print("Loại tài khoản không hợp lệ")
            except ValueError:
                print("Giá trị nhập không hợp lệ. Hủy thao tác.")

        elif choice == '2':
            if current_account is None:
                print(
                    "Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            print("--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {current_account.__class__.__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.owner_name}")
            print(f"Số dư: {format_currency(current_account.balance)}")
            if hasattr(current_account, 'interest_rate'):
                print(
                    f"Lãi suất: {float(getattr(current_account, 'interest_rate'))*100:.1f}% / năm")
            mro = current_account.__class__.mro()
            print("MRO:")
            for cls in mro:
                print(f" - {cls.__name__}")

        elif choice == '3':
            if current_account is None:
                print("Vui lòng mở tài khoản trước.")
                continue
            print("--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            t = input("Chọn giao dịch (1-2): ").strip()
            try:
                amt = float(input("Nhập số tiền: ").replace(',', '').strip())
            except ValueError:
                print("Số tiền không hợp lệ")
                continue

            try:
                if t == '1':
                    current_account.deposit(amt)
                    reward = 0.0
                    if isinstance(current_account, DigitalPremiumMixin):
                        reward = current_account.cashback_reward(amt)
                        if reward > 0:
                            print(
                                f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({format_currency(reward)}) vào tài khoản!")
                    print("Nạp tiền thành công!")
                    print(
                        f"Số dư mới: {format_currency(current_account.balance)}")
                elif t == '2':
                    if isinstance(current_account, SavingsAccount) and not isinstance(current_account, CreditAccount):
                        fee = current_account.withdraw(amt)
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {format_currency(amt)}")
                        print(
                            f"Phí phạt rút trước hạn (2%): {format_currency(fee)}")
                        print(
                            f"Số dư còn lại: {format_currency(current_account.balance)}")
                    else:
                        current_account.withdraw(amt)
                        print("Rút tiền thành công!")
                        print(f"Số tiền rút: {format_currency(amt)}")
                        print(
                            f"Số dư hiện tại: {format_currency(current_account.balance)}")
                else:
                    print("Giao dịch không hợp lệ")
            except Exception as e:
                print(e)

        elif choice == '4':
            if current_account is None:
                print("Vui lòng mở tài khoản trước.")
                continue
            print("--- TÍNH LÃI ĐỊNH KỲ ---")
            if isinstance(current_account, SavingsAccount):
                print(
                    f"Số dư trước tính lãi: {format_currency(current_account.balance)}")
                rate = current_account.interest_rate
                interest = current_account.apply_interest()
                print(f"Lãi suất năm: {rate*100:.1f}%")
                print(f"Tiền lãi nhận được: +{format_currency(interest)}")
                print(
                    f"Số dư mới sau khi cộng lãi: {format_currency(current_account.balance)}")
            else:
                print("Tài khoản hiện tại không hỗ trợ tính lãi định kỳ.")

        elif choice == '5':
            if current_account is None or len(accounts) < 2:
                print(
                    "Cần có ít nhất 2 tài khoản và chọn một tài khoản hiện tại để so sánh/gộp.")
                continue
            print("--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(
                f"Tài khoản hiện tại (A): {current_account.owner_name} (Số dư: {format_currency(current_account.balance)})")
            print("Danh sách tài khoản khác:")
            others = [a for a in accounts if a is not current_account]
            for i, a in enumerate(others, start=1):
                print(
                    f"{i}. {a.account_number} ({a.owner_name} - Số dư: {format_currency(a.balance)})")
            idx = input("Chọn tài khoản đối ứng (số): ").strip()
            try:
                idx_i = int(idx) - 1
                other = others[idx_i]
            except Exception:
                print("Lựa chọn không hợp lệ")
                continue
            if current_account < other:
                print(
                    "[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
            else:
                print(
                    "[Kết quả So sánh (__lt__)]: Số dư tài khoản A KHÔNG NHỎ HƠN số dư tài khoản B.")
            total = current_account + other
            print(
                f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {format_currency(total)}")

        elif choice == '6':
            if current_account is None:
                print("Vui lòng mở tài khoản trước.")
                continue
            print("--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            g = input("Chọn cổng thanh toán (1-2): ").strip()
            try:
                amt = float(
                    input("Nhập số tiền hóa đơn: ").replace(',', '').strip())
            except ValueError:
                print("Số tiền không hợp lệ")
                continue
            gateway = VNPayGateway() if g == '1' else ViettelMoneyGateway() if g == '2' else None
            try:
                process_payment(gateway, current_account, amt)
                print("Xác thực thanh toán bằng Duck Typing thành công!")
                print(
                    f"Tài khoản đã thanh toán hóa đơn giá trị: {format_currency(amt)}.")
                print(
                    f"Số dư mới: {format_currency(current_account.balance)}.")
            except AttributeError as ae:
                print(ae)
            except Exception as e:
                print(e)

        elif choice == '7':
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn không hợp lệ. Vui lòng chọn 1-7.")


if __name__ == '__main__':
    main()

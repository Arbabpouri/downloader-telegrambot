from typing import Iterable, Optional
from models.channel_model import ChannelModel
from models.user_model import UserModel
from settings.config import BOT_NAME, BOT_USERNAME, DELETE_MEDIA_TIME_LIMIT

# region functions

def bot_stats(users: int, channels: int, users_today: int, users_7day: int, users_30day: int, downloads_today: int) -> str:
    return (
        f"📊 <b>آمار کلی ربات</b>\n\n"
        f"🫂 <b>کاربران کل:</b> <code>{users:,}</code>\n"
        f"🔐 <b>کانال‌های قفل شده:</b> <code>{channels:,}</code>\n"
        f"📥 <b>دانلود امروز:</b> <code>{downloads_today:,}</code>\n"
        f"👤 <b>کاربران امروز:</b> <code>{users_today:,}</code>\n"
        f"📅 <b>کاربران ۷ روز گذشته:</b> <code>{users_7day:,}</code>\n"
        f"📆 <b>کاربران ۳۰ روز گذشته:</b> <code>{users_30day:,}</code>\n"
    )


def show_admins(admins: Iterable[UserModel]) -> str:
    message = "👥 <b>لیست مدیران ربات:</b>\n\n"
    for index, admin in enumerate(admins, start=1):
        message += f"{index}. 👤 <b>ادمین:</b> <code>{admin.user_id}</code>\n"
    return message


def message_sended(success_num: int) -> str:
    return f"✅ <b>پیام شما با موفقیت به</b> <code>{success_num:,}</code> <b>کاربر ارسال شد</b>."


def channel_deleted(channel: ChannelModel) -> str:
    return (
        "🗑 <b>کانال زیر به دلیل حذف ربات از مدیران، از سیستم پاک شد:</b>\n\n"
        f"🆔 <b>ID:</b> <code>{channel.channel_id}</code>\n"
        f"📛 <b>عنوان:</b> <code>{channel.channel_name}</code>\n"
        f"🔗 <b>لینک:</b> <a href='{channel.channel_url}'>ورود به کانال</a>\n"
    )


def user_info(user: UserModel) -> str:
    return (
        "ℹ <b>اطلاعات کاربر:</b>\n\n"
        f"🆔 <b>آیدی عددی:</b> <code>{user.user_id}</code>\n"
        f"💰 <b>موجودی:</b> <code>{user.balance:,} تومان</code>\n"
        f"⛓ <b>تعداد زیرمجموعه:</b> <code>{len(user.users_referrals)}</code>\n"
    )


def increase_user_balance(value: float | int) -> str:
    return f"<b>🎈 کاربر گرامی مقدار <code>{value:,}</code> تومان توسط ادمین به حساب شما اضافه شد</b>"


def reduce_user_balance(value: float | int) -> str:
    return f"<b>🎋 کاربر گرامی مقدار <code>{value:,}</code> تومان توسط ادمین از حساب شما کسر شد</b>"


def media_downloaded(title: Optional[str] = None, description: Optional[str] = None) -> str:
    text = ""
    if title:
        text += f"📌 <b>{title}</b>\n"
    if description:
        text += f"📝 {description}\n"

    if len(text) > 500:
        text = text[:400] + " ...\n\n"

    text += f"🚀 <i>Downloaded By</i> <a href='https://t.me/{BOT_USERNAME}'>{BOT_NAME}</a>"
    return text

# endregion

# region variable

ADMIN_PANEL = "💢 <b>به پنل مدیریت خوش آمدید</b>"
CONTACT_US = "💬 <b>ارتباط با ما از طریق دکمه زیر.</b> 👇"
SELECT = "⭕️ <b>یک گزینه را انتخاب کنید:</b> 👇"
BACKED = "🔙 <b>بازگشت انجام شد</b>"
NEW_UPDATE = "💭 <i>این بخش در بروزرسانی‌های بعدی اضافه می‌شود</i>"
CANCELED = "❤️ <b>عملیات با موفقیت لغو شد</b>"
DELETED = "❌ <b>با موفقیت حذف شد</b>"
ADDED = "✅ <b>با موفقیت اضافه شد</b>"
NO_YOU = "⛔ <b>نمی‌توانید روی خودتان عملیاتی انجام دهید</b>"
IS_CREATOR = "⛔ <b>این کاربر سازنده ربات است</b>"
USER_EXIST = "👤 <b>این شخص در لیست وجود دارد</b>"
USER_NOT_EXIST = "👤 <b>این شخص در لیست وجود ندارد، لطفاً بررسی کنید</b>"
ENTER_USER_ID = "🔢 <b>لطفاً آیدی عددی را ارسال کنید:</b>"
ENTER_TEXT = "📜 <b>لطفاً متن خود را ارسال کنید:</b>"
ENTER_VALUE = "📊 <b>لطفاً مقدار را وارد کنید:</b>"
ADD_CHANNEL = "📌 <b>ابتدا ربات را مدیر کانال کنید، سپس یک پیام از کانال فوروارد کنید</b>"
ENTER_URL = "🔑 <b>لطفاً لینک را ارسال کنید:</b>"
PLEASE_START_BOT = "⚠ <b>کاربر باید ابتدا ربات را استارت کند</b>"
ENTER_NUMBER = "⛔ <b>فقط مقدار عددی وارد کنید</b>"
BOT_NOT_ADMIN = "🤖 <b>ربات در کانال مدیر نیست</b>"
ERROR = "📍 <b>خطایی رخ داد، لطفاً بعداً دوباره تلاش کنید</b>"
UPDATED = "💥 <b>بروزرسانی انجام شد</b>"
TEXT_IS_LONG = "❌ <b>تعداد کاراکترها زیاد است، لطفاً کوتاه‌تر کنید</b>"
ENTER_MESSAGE = "💎 <b>لطفاً پیام خود را ارسال کنید</b>"
SENDING = "📌 <b>در حال ارسال...</b>"
CHANNEL_ALREADY_EXIST = "⚠ <b>این کانال قبلاً ثبت شده است</b>"
JOIN_TO_CHANNELS = "⚠ <b>برای استفاده از ربات باید در کانال‌های زیر عضو شوید:</b>"
NOT_SEND = "🧶 <b>پیام ارسال نشد، احتمالاً کاربر ربات را بلاک کرده است</b>"
SENDED = "✨ <b>پیام با موفقیت ارسال شد</b>"
SEND_AMOUNT = "💰 <b>مقدار را ارسال کنید:</b>"
MEDIA_NOT_FOUND = "✨ <b>رسانه‌ای برای دانلود پیدا نشد</b> 👀"
UPLOADING = "📤 <b>در حال آپلود...</b>"
PLEASE_WAIT = "⏳ <b>لطفاً منتظر بمانید...</b>"
DELETE_MEDIA_WARN = f"🚫 <b>به علت وجود رسانه های غیر اخلاقی, رسانه های ارسالی تا <code>{DELETE_MEDIA_TIME_LIMIT}</code> ثانیه دیگر پاک میشود, لطفا آنها را در جایی ذخیره کنید</b>"

# endregion

# region variable for change

class StringsVariableChangable:
    START_MENU = "<b>سلام، فقط کافیه لینک چیزی که میخوای دانلود کنی رو کپی کنی و اینجا بفرستی ❤️</b>"
    RULES = "متن پیش فرض قوانین"
    HELP = "متن پیش فرض راهنما"
    MESSAGE_TO_SUPPORT_TEXT = "متن پیشفرض توجیح کاربر برای پیام به پشتیبانی"

# endregion
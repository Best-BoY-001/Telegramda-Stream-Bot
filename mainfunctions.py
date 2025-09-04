import os, asyncio
from aiogram import Bot, Router, html, F
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import KeyboardButton, ReplyKeyboardMarkup, ReplyKeyboardRemove, Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from stream import *
from conf import main_buttons

#Papkani razmerini aniqlash funksiyasi
def razmer(folder_path):
    hajm = 0
    for path, folders, files in os.walk(folder_path):
        for file in files:
            file_path = os.path.join(path, file)
            hajm += os.path.getsize(file_path)
    return round(hajm / (1024 * 1024), 2)

#Tugma yaratish funksiyasi
def Buttons(buttons, back=0, input_text=None):
    tugmalar = []
    for button in buttons:
        tugmalar.append([KeyboardButton(text=button)])
    if back:tugmalar.append([KeyboardButton(text="🔝 Asosiy Menyu")])
    return ReplyKeyboardMarkup(keyboard=tugmalar, input_field_placeholder=input_text, resize_keyboard=True)

#Holatlar
class H(StatesGroup):
    upload_video, delete_video, stream, rtmps = State(), State(), State(), State()

router = Router()
router.message.filter(F.from_user.id.in_([1646156296]))

rtmps_url = "rtmps://dc4-1.rtmp.t.me/s/1520521465:PN62bkkU26_reZZwDMSi2A"

location = os.path.join(os.path.dirname(os.path.abspath(__file__)), "video")

files = os.listdir(location)

file = files[0]

stop = False
async def play():
    global stop
    stop = False
    return await start_stream(os.path.join(location, file), rtmps_url)

#Boshlash funksiyasi
@router.startup()
async def startup_answer(bot: Bot):
    await bot.send_message(1646156296, "Bot ishga tushdi! ✅")

#To'xtash funksiyasi
@router.shutdown()
async def shutdown_answer(bot: Bot):
    await bot.send_message(1646156296, "Bot ishdan to'xtadi! ❗", reply_markup=ReplyKeyboardRemove())

#Start funksiyasi
@router.message(CommandStart())
async def start_answer(message: Message) -> None:
    await message.delete()
    await message.answer(f"Assalomu alaykum {html.bold(message.from_user.full_name)}!", reply_markup=Buttons(main_buttons))

#Papkani razmerini bilish funksiyasi
@router.message(Command("razmer"))
async def razmer_answer(message: Message) -> None:
    await message.delete()
    await message.answer(f"Serverdagi fayllar hajmi: {razmer(location)} MB", reply_markup=Buttons(main_buttons))

#Bekor qilish funksiyasi
@router.message(F.text == "🚫 Bekor qilish")
async def cancel_answer(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer("🚫 Bekor qilindi", reply_markup=Buttons(main_buttons))

#Video yuklash, Holatni faollashtirish
@router.message(F.text == "Serverga video yuklash: 📤")
async def upload_video_answer(message: Message, state: FSMContext) -> None:
    await state.set_state(H.upload_video)
    await message.answer("Marhamad, serverga yuklamoqchi bo'lgan videoingizni yuboring!", reply_markup=Buttons(["🚫 Bekor qilish"]))

#Video yuklash, Videoni qabul qilish
@router.message(F.video, H.upload_video)
async def upload_video_answer(message: Message, state: FSMContext) -> None:
    await message.send_copy(chat_id=1646156296)
    await message.answer("🎥 Video yuklab olinmoqda", reply_markup=Buttons(main_buttons))
    await state.clear()

#Video yuklash, mustasno holatlar
@router.message(H.upload_video)
async def upload_video_answer(message: Message) -> None:
    await message.answer("Iltimos, serverga yuklamoqchi bo'lgan videoingizni yuboring!", reply_markup=Buttons(["🚫 Bekor qilish"]))

#Videoni o'chirib tashlash, Holatni faollashtirish
@router.message(F.text == "Serverdan videoni olib tashlash: 🗑️")
async def delete_video_answer(message: Message, state: FSMContext) -> None:
    await state.set_state(H.delete_video)
    buttons = os.listdir(location)
    await message.answer("O'chirmoqchi bo'lgan videoingizni tanlang!", reply_markup=Buttons(buttons+["🚫 Bekor qilish"]))

#Videoni o'chirib tashlash, O'chirish
@router.message(H.delete_video)
async def delete_video_answer(message: Message, state: FSMContext) -> None:
    buttons = os.listdir(location)
    if message.text is None:
        return await message.answer("Iltimos, o'chirmoqchi bo'lgan videoingizni tanlang!", reply_markup=Buttons(buttons+["🚫 Bekor qilish"]))
    if message.text not in buttons:
        return await message.answer("O'chirmoqchi bo'lgan videoingizni tanlang!", reply_markup=Buttons(buttons+["🚫 Bekor qilish"]))
    await state.clear()
    file_path = os.path.join(location, message.text)
    try:
        os.remove(file_path)
        await message.answer(f"{message.text} fayli serverdan olib tashlandi!", reply_markup=Buttons(main_buttons))
    except Exception as e:
        await message.answer(f"Xato: {e}", reply_markup=Button(main_buttons))

#Eferga video uzatish, holatni faollashtirish
@router.message(F.text == "Efir uchun video tanlash: 🎞️")
async def stream_answer(message: Message, state: FSMContext) -> None:
    await state.set_state(H.stream)
    buttons = os.listdir(location)
    await message.answer("Eferga uzatiladigan videoni tanlang!", reply_markup=Buttons(buttons+["🚫 Bekor qilish"]))

#Efirga video uzatish, videoni tanlash
@router.message(H.stream)
async def stream_answer(message: Message, state: FSMContext) -> None:
    global file, stop
    buttons = os.listdir(location)
    if message.text not in buttons:
        return await message.answer("Iltimos, Efirga uzatiladigan videoni tanlang!", reply_markup=Buttons(buttons+["🚫 Bekor qilish"]))
    await state.clear()
    file = message.text.strip()
    if is_streaming():
        stop = True
        await stop_stream()
    result = await play()
    await message.answer(f"{result}", reply_markup=Buttons(main_buttons))

#rtmps_url o'rnatish, Holatni faollashtirish
@router.message(F.text == "RTMPS URL o'rnatish: 🔗")
async def rtmps_url_answer(message: Message, state: FSMContext) -> None:
    await state.set_state(H.rtmps)
    await message.answer("Video chat uchun yangi RTMPS URL manzilini yuboring! 🔗", reply_markup=Buttons(["🚫 Bekor qilish"]))

#RTMPS IRL o'rnatish, havolani qabul qilish
@router.message(F.text, H.rtmps)
async def rtmps_url_answer(message: Message, state: FSMContext) -> None:
    global rtmps_url
    if not message.text.startswith("rtmps://"):
        return await message.answer("Xato RTMPS URL manzili kiritildi!\nRTMPS URL manzili {html.code('rtmps://')} bilan boshlanishi kerak!", reply_markup=Buttons(["🚫 Bekor qilish"]))
    rtmps_url = message.text.strip()
    await message.answer("RTMPS URL manzili muvofaqiyatli o'zgartirildi!", reply_markup=Buttons(main_buttons))


@router.message(Command("status"))
async def status_answer(message: Message) -> None:
    await message.delete()
    await message.answer(f"{is_streaming()}")

@router.message(Command("stop"))
async def stop_answer(message: Message) -> None:
    global stop
    await message.delete()
    stop = True
    await stop_stream()
    await message.answer("Stream to'xtadi")

async def round_play():
    global files, file
    while True:
        if stop or is_streaming():
            await asyncio.sleep(1)
        else:
            files = os.listdir(location)
            indx = ((files.index(file) + 1) % len(files))
            file = files[indx]
            result = await play()
            print(result)


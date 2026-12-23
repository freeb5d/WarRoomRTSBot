import { api } from 'sdk';

const APP_URL = 'https://app9048733248.tgcloud.ai/';

export default async function (message) {
  if (message.chat.type !== 'private') return; // web_app buttons only work in private chats
  const room = /^\/start ([A-Z0-9]{8})$/.exec(message.text ?? '')?.[1];
  await api.sendMessage({
    chat_id: message.chat.id,
    text: room ? `دعوت شدی به اتاق ${room}` : 'War Room: تست اتصال بازیکن‌ها',
    reply_markup: { inline_keyboard: [[{
      text: room ? 'ورود به اتاق' : 'ساختن اتاق',
      web_app: { url: room ? `${APP_URL}?room=${room}` : APP_URL },
    }]] },
  });
}

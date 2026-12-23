import { api } from 'sdk';

const APP_URL = 'https://app9048733248.tgcloud.ai/';

export default async function (message) {
  if (message.chat.type !== 'private') return; // web_app buttons only work in private chats
  const room = /^\/start ([A-Z0-9]{8})$/.exec(message.text ?? '')?.[1];
  // The bot-wide default reads back as "commands", so set the Play button per chat too.
  await api.setChatMenuButton({ chat_id: message.chat.id, menu_button: { type: 'web_app', text: 'Play', web_app: { url: APP_URL } } });
  await api.sendMessage({
    chat_id: message.chat.id,
    text: room ? `You're invited to room ${room}.` : 'War Room: six armies, one battlefield. Open a room and invite your friends.',
    reply_markup: { inline_keyboard: [[{
      text: room ? 'Join the room' : 'Open a room',
      web_app: { url: room ? `${APP_URL}?room=${room}` : APP_URL },
    }]] },
  });
}

// Run once after creating the bot: npx tgcloud run tasks/setup '{}'
import { api } from 'sdk';

const url = 'https://app9048733248.tgcloud.ai/';

export default async function () {
  await api.setMyCommands({ commands: [{ command: 'start', description: 'Open a room' }] });
  const set = await api.setChatMenuButton({ menu_button: { type: 'web_app', text: 'Play', web_app: { url } } });
  console.log(JSON.stringify({ set, button: await api.getChatMenuButton() }));
}

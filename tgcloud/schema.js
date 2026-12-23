import { table, integer, text, index } from 'sdk/db';

export const rooms = table('rooms', {
  id:       text('id').primaryKey(),
  host:     text('host').notNull(),     // peer id
  settings: text('settings').notNull(), // JSON, see lib/rules.js
  match:    text('match'),              // JSON of the resolved setup once started
  seen:     integer('seen').notNull(),
});

export const peers = table('peers', {
  id:     text('id').primaryKey(), // "<telegram user id>-<device session>"
  room:   text('room').notNull(),
  name:   text('name').notNull(),
  photo:  text('photo'),           // Telegram profile picture, if the player's privacy allows it
  joined: integer('joined').notNull(),
  seen:   integer('seen').notNull(),
  army:   text('army'),                        // null = random
  start:  integer('start').notNull().default(-1), // -1 = random
  team:   integer('team').notNull().default(0),
  ready:  integer('ready').notNull().default(0),
}, (t) => ({ roomIdx: index('idx_peers_room').on(t.room) }));

export const signals = table('signals', {
  id:       integer('id').primaryKey({ autoIncrement: true }),
  room:     text('room').notNull(),
  fromPeer: text('from_peer').notNull(),
  toPeer:   text('to_peer').notNull(),
  data:     text('data').notNull(),
  created:  integer('created').notNull(),
}, (t) => ({ toIdx: index('idx_signals_to').on(t.toPeer, t.id) }));

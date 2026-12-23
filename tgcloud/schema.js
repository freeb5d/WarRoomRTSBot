import { table, integer, text, index } from 'sdk/db';

export const peers = table('peers', {
  id:   text('id').primaryKey(), // "<telegram user id>-<device session>"
  room: text('room').notNull(),
  name: text('name').notNull(),
  seen: integer('seen').notNull(),
}, (t) => ({ roomIdx: index('idx_peers_room').on(t.room) }));

export const signals = table('signals', {
  id:       integer('id').primaryKey({ autoIncrement: true }),
  room:     text('room').notNull(),
  fromPeer: text('from_peer').notNull(),
  toPeer:   text('to_peer').notNull(),
  data:     text('data').notNull(),
  created:  integer('created').notNull(),
}, (t) => ({ toIdx: index('idx_signals_to').on(t.toPeer, t.id) }));

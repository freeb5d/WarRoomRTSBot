import { db } from 'sdk';
import { sql } from 'sdk/db';

export default async function () {
  const old = Math.floor(Date.now() / 1000) - 3600;
  await db.run(sql`DELETE FROM signals WHERE created < ${old}`);
  await db.run(sql`DELETE FROM peers WHERE seen < ${old}`);
  await db.run(sql`DELETE FROM rooms WHERE seen < ${old}`);
}

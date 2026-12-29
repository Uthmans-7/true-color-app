/* Saves one anonymous event. The database role can only add rows, never read them. */
import { neon } from '@neondatabase/serverless';

const ALLOWED = {
  kind: ['visit', 'pick', 'opinion', 'screen'],
  version: ['original', 'halfway', 'classic', 'bluer', 'yellower', 'pinker'],
  opinion: ['closer', 'same', 'worse'],
  screen_mode: ['vivid', 'natural', 'not sure'],
};
const NEEDS = { visit: [], pick: ['version'], opinion: ['version', 'opinion'], screen: ['screen_mode'] };
const UUID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/;

/** Returns a clean event, or null if anything in it is not expected. */
export function cleaned(body) {
  if (!body || typeof body !== 'object' || !UUID.test(body.visit)) return null;
  const event = { visit: body.visit };
  for (const [name, values] of Object.entries(ALLOWED)) {
    if (body[name] != null && !values.includes(body[name])) return null;
    event[name] = body[name] ?? null;
  }
  if (!event.kind || NEEDS[event.kind].some(name => !event[name])) return null;
  for (const name of ['model', 'browser', 'screen_size']) {
    const text = body[name];
    event[name] = typeof text === 'string' && text.trim() ? text.replace(/[^\w .()+\-/]/g, '').slice(0, 60) : null;
  }
  return event;
}

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).end();
  const from = req.headers['sec-fetch-site'];
  if (from && from !== 'same-origin') return res.status(403).end();
  let event;
  try { event = cleaned(req.body) } catch { event = null }
  if (!event) return res.status(400).end();
  try {
    const sql = neon(process.env.DATABASE_URL);
    await sql`insert into events (visit, kind, model, browser, screen_size, version, opinion, screen_mode)
      values (${event.visit}, ${event.kind}, ${event.model}, ${event.browser}, ${event.screen_size},
              ${event.version}, ${event.opinion}, ${event.screen_mode})`;
    return res.status(204).end();
  } catch (error) {
    console.error('Event was not saved:', error.message);
    return res.status(503).end();
  }
}

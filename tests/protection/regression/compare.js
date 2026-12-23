// Same seeded mix on the direct or the protected path. No thresholds: none are agreed.
import http from "k6/http";
import { check } from "k6";

const base = __ENV.BASE, seconds = __ENV.SECONDS;
export const options = {
  insecureSkipTLSVerify: true,          // synthetic authority; identity is tested in us1
  hosts: { "a.example.test": "127.0.0.1", "origin-a.example.test": "127.0.0.1" },
  summaryTrendStats: ["med", "p(95)", "p(99)", "max"],
  scenarios: { mix: { executor: "constant-arrival-rate", rate: Number(__ENV.RATE), timeUnit: "1s",
                      duration: `${seconds}s`, preAllocatedVUs: 50, maxVUs: 500 } },
};
const json = { headers: { "Content-Type": "application/json" } };

export default function () {
  const choice = __ITER % 3;
  const response = choice === 0 ? http.get(`${base}/`)
    : choice === 1 ? http.post(`${base}/items`, JSON.stringify({ description: "O'Brien's goat ".repeat(20) }), json)
    : http.get(`${base}/me`, { headers: { Cookie: "session=alice" } });
  check(response, { ok: (r) => r.status === 200 });
}

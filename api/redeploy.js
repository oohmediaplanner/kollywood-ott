// Called daily by Vercel Cron; starts a fresh build so the catalog updates.
module.exports = async (req, res) => {
  const secret = process.env.CRON_SECRET;
  if (!secret || req.headers.authorization !== `Bearer ${secret}`) {
    return res.status(401).send("Unauthorized");
  }
  const r = await fetch(process.env.DEPLOY_HOOK_URL, { method: "POST" });
  res.status(r.ok ? 200 : 502).send(r.ok ? "Rebuild started" : "Deploy hook failed");
};

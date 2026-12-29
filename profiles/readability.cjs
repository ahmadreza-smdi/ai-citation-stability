"use strict";
const fs = require("node:fs");
const path = require("node:path");
const moz = process.env.LOCAL_MOZILLA || "@mozilla/readability";
const dom = process.env.LOCAL_JSDOM || "jsdom";
if (require(path.join(moz,"package.json")).version !== "0.6.0" ||
    require(path.join(dom,"package.json")).version !== "29.1.1") {
  throw Error("The reference run uses Readability 0.6.0 and jsdom 29.1.1");
}
const {Readability} = require(moz);
const {JSDOM} = require(dom);
const pages = JSON.parse(fs.readFileSync(0, "utf8"));
const results = pages.map(({html,url}) => {
  const page = new JSDOM(html,{url});
  try {
    const result = new Readability(page.window.document).parse();
    return {site:result?.siteName ?? "", author:result?.byline ?? ""};
  } finally {
    page.window.close();
  }
});
process.stdout.write(JSON.stringify(results));

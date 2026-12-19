import {test} from "node:test";
import assert from "node:assert/strict";
import {playerURL,withinTextLimit} from "../app/static/providers.js";
test("YouTube uses the selected video with the privacy-enhanced player origin",()=>{
  assert.equal(playerURL("youtube",new URL("https://www.youtube.com/watch?v=AbC1234_-xy")),"https://www.youtube-nocookie.com/embed/AbC1234_-xy?autoplay=1");
});
test("Instagram uses its canonical reel or post player",()=>{
  for(const path of ["/p/Test/","/reel/Test/"])assert.equal(playerURL("instagram",new URL("https://www.instagram.com"+path)),"https://www.instagram.com"+path+"embed/");
});
test("unrecognized sources and incomplete references cannot become players",()=>{
  for(const url of ["https://example.test/video","https://www.youtube.com/watch"])assert.throws(()=>playerURL("youtube",new URL(url)));
});
test("Unicode field lengths count code points",()=>{
  assert.equal(withinTextLimit("🎬".repeat(120),120),true);
  assert.equal(withinTextLimit("🎬".repeat(121),120),false);
});

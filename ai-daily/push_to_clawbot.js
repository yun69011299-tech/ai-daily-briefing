/**
 * push_to_clawbot.js  v2
 * 通过腾讯 iLink 接口，将文本消息和文件推送到用户微信的 ClawBot 对话。
 * 凭证来自 WorkBuddy 的 settings.json -> claw.users.<uid>.channels.weixinClawBot
 *
 * 用法:
 *   node push_to_clawbot.js "要发送的文本"
 *   node push_to_clawbot.js --file message.txt          // 读取文本文件内容作为消息发送
 *   node push_to_clawbot.js --attach /path/to/file.html  // 发送文件附件
 *   node push_to_clawbot.js --file message.txt --attach /path/to/file.html  // 文本+文件
 */

const fs = require("fs");
const path = require("path");
const crypto = require("crypto");

const CDN_BASE_URL = "https://novac2c.cdn.weixin.qq.com/c2c";

// ---- 从 settings.json 读取 ClawBot 凭证 ----
function loadCredentials() {
  const settingsPath = path.join(
    process.env.USERPROFILE || process.env.HOME,
    ".workbuddy",
    "settings.json"
  );
  const settings = JSON.parse(fs.readFileSync(settingsPath, "utf-8"));
  const users = settings.claw && settings.claw.users;
  if (!users) throw new Error("settings.json 中未找到 claw.users");
  const uid = Object.keys(users)[0];
  const ch = users[uid].channels.weixinClawBot;
  if (!ch || !ch.enabled) throw new Error("weixinClawBot 通道未启用");
  return {
    token: ch.botToken,
    toUserId: ch.userId,
    baseUrl: ch.baseUrl || "https://ilinkai.weixin.qq.com"
  };
}

function randomWechatUin() {
  return Buffer.from(String(Math.floor(Math.random() * 1e9))).toString("base64");
}

// ---- AES-128-ECB 加密 ----
function aesEcbPaddedSize(rawSize) {
  return 16 * Math.ceil((rawSize + 1) / 16);
}

function encryptAesEcb(data, keyRawBytes) {
  const cipher = crypto.createCipheriv("aes-128-ecb", keyRawBytes, null);
  return Buffer.concat([cipher.update(data), cipher.final()]);
}

// ---- 通用请求头 ----
function buildHeaders(bodyStr, cred) {
  return {
    "Content-Type": "application/json",
    AuthorizationType: "ilink_bot_token",
    Authorization: "Bearer " + cred.token,
    "X-WECHAT-UIN": randomWechatUin(),
    "Content-Length": String(Buffer.byteLength(bodyStr, "utf-8"))
  };
}

// ---- 发送文本消息 ----
function buildTextBody(text, cred) {
  return {
    msg: {
      from_user_id: "",
      to_user_id: cred.toUserId,
      client_id: "cbc-" + Date.now() + "-" + Math.random().toString(36).slice(2, 8),
      message_type: 2,
      message_state: 2,
      item_list: [{ type: 1, text_item: { text: text } }]
    },
    base_info: { channel_version: "cbc-1.0.0" }
  };
}

async function pushText(text, cred) {
  const body = buildTextBody(text, cred);
  const bodyStr = JSON.stringify(body);
  const headers = buildHeaders(bodyStr, cred);

  const res = await fetch(cred.baseUrl + "/ilink/bot/sendmessage", {
    method: "POST",
    headers: headers,
    body: bodyStr
  });
  const respText = await res.text();
  if (!res.ok) {
    throw new Error("文本推送失败 HTTP " + res.status + ": " + respText);
  }
  const respJson = JSON.parse(respText);
  if (respJson.ret !== undefined && respJson.ret !== 0) {
    throw new Error("文本推送被服务器拒绝 ret=" + respJson.ret + ": " + (respJson.errmsg || "unknown"));
  }
  return respText;
}

// ---- 步骤1: 获取上传 URL ----
async function getUploadUrl(filePath, cred, mediaType) {
  const fileBuffer = fs.readFileSync(filePath);
  const rawSize = fileBuffer.length;
  const md5 = crypto.createHash("md5").update(fileBuffer).digest("hex");
  const paddedSize = aesEcbPaddedSize(rawSize);
  const filekey = crypto.randomBytes(16).toString("hex");
  const aesKeyRaw = crypto.randomBytes(16);
  const aesKeyHex = aesKeyRaw.toString("hex");

  const reqBody = {
    filekey: filekey,
    media_type: mediaType,
    to_user_id: cred.toUserId,
    rawsize: rawSize,
    rawfilemd5: md5,
    filesize: paddedSize,
    no_need_thumb: true,
    aeskey: aesKeyHex,
    base_info: { channel_version: "cbc-1.0.0" }
  };

  const bodyStr = JSON.stringify(reqBody);
  const headers = buildHeaders(bodyStr, cred);

  const res = await fetch(cred.baseUrl + "/ilink/bot/getuploadurl", {
    method: "POST",
    headers: headers,
    body: bodyStr
  });
  const respText = await res.text();
  if (!res.ok) {
    throw new Error("getUploadUrl 失败 HTTP " + res.status + ": " + respText);
  }
  const resp = JSON.parse(respText);
  if (resp.ret !== undefined && resp.ret !== 0) {
    throw new Error("getUploadUrl 被服务器拒绝 ret=" + resp.ret + ": " + (resp.errmsg || "unknown"));
  }

  let uploadUrl;
  if (resp.upload_full_url) {
    uploadUrl = resp.upload_full_url;
  } else if (resp.upload_param) {
    uploadUrl = CDN_BASE_URL + "/upload?encrypted_query_param=" +
      encodeURIComponent(resp.upload_param) + "&filekey=" + encodeURIComponent(filekey);
  } else {
    throw new Error("getUploadUrl 返回无 upload_param: " + respText);
  }

  return {
    uploadUrl: uploadUrl,
    aesKeyRaw: aesKeyRaw,
    aesKeyHex: aesKeyHex,
    fileBuffer: fileBuffer,
    rawSize: rawSize,
    paddedSize: paddedSize,
    fileName: path.basename(filePath)
  };
}

// ---- 步骤2: 加密并上传到 CDN ----
async function uploadToCdn(uploadInfo) {
  const encryptedData = encryptAesEcb(uploadInfo.fileBuffer, uploadInfo.aesKeyRaw);

  const res = await fetch(uploadInfo.uploadUrl, {
    method: "POST",
    headers: { "Content-Type": "application/octet-stream" },
    body: new Uint8Array(encryptedData)
  });

  if (!res.ok) {
    const errMsg = res.headers.get("x-error-message") || "status " + res.status;
    throw new Error("CDN 上传失败: " + errMsg);
  }

  const downloadParam = res.headers.get("x-encrypted-param");
  if (!downloadParam) {
    throw new Error("CDN 上传响应缺少 x-encrypted-param 头");
  }

  return {
    downloadEncryptedQueryParam: downloadParam,
    aesKeyHex: uploadInfo.aesKeyHex,
    rawSize: uploadInfo.rawSize,
    paddedSize: uploadInfo.paddedSize,
    fileName: uploadInfo.fileName
  };
}

// ---- 步骤3: 发送文件消息 ----
async function pushFile(fileInfo, cred) {
  const aesKeyBase64 = Buffer.from(fileInfo.aesKeyHex).toString("base64");

  const body = {
    msg: {
      from_user_id: "",
      to_user_id: cred.toUserId,
      client_id: "cbc-" + Date.now() + "-" + Math.random().toString(36).slice(2, 8),
      message_type: 2,
      message_state: 2,
      item_list: [{
        type: 4,
        file_item: {
          media: {
            encrypt_query_param: fileInfo.downloadEncryptedQueryParam,
            aes_key: aesKeyBase64,
            encrypt_type: 1
          },
          file_name: fileInfo.fileName,
          len: String(fileInfo.paddedSize)
        }
      }]
    },
    base_info: { channel_version: "cbc-1.0.0" }
  };

  const bodyStr = JSON.stringify(body);
  const headers = buildHeaders(bodyStr, cred);

  const res = await fetch(cred.baseUrl + "/ilink/bot/sendmessage", {
    method: "POST",
    headers: headers,
    body: bodyStr
  });
  const respText = await res.text();
  if (!res.ok) {
    throw new Error("文件推送失败 HTTP " + res.status + ": " + respText);
  }
  const respJson = JSON.parse(respText);
  if (respJson.ret !== undefined && respJson.ret !== 0) {
    throw new Error("文件推送被服务器拒绝 ret=" + respJson.ret + ": " + (respJson.errmsg || "unknown"));
  }
  return respText;
}

// ---- 主逻辑 ----
(async () => {
  const args = process.argv.slice(2);
  const hasAttach = args.includes("--attach");
  const hasFile = args.includes("--file");
  let text = "";
  let attachPath = "";

  if (hasAttach) {
    const idx = args.indexOf("--attach");
    attachPath = args[idx + 1];
    if (!attachPath || !fs.existsSync(attachPath)) {
      console.error("附件文件不存在: " + attachPath);
      process.exit(1);
    }
  }

  if (hasFile) {
    const idx = args.indexOf("--file");
    const textFilePath = args[idx + 1];
    if (textFilePath) {
      text = fs.readFileSync(textFilePath, "utf-8").trim();
    }
  } else if (!hasAttach) {
    text = args.join(" ");
  }

  if (!text && !attachPath) {
    console.error('用法: node push_to_clawbot.js "文本" | --file msg.txt | --attach /path/file [--file msg.txt --attach /path/file]');
    process.exit(1);
  }

  const cred = loadCredentials();

  try {
    // 发送文本消息
    if (text) {
      console.log("正在发送文本消息...");
      const textResult = await pushText(text, cred);
      console.log("text result:", textResult);
      console.log("text push ok");
    }

    // 发送文件附件
    if (attachPath) {
      console.log("正在上传文件: " + attachPath);
      const uploadInfo = await getUploadUrl(attachPath, cred, 3);
      console.log("getUploadUrl ok, uploading to CDN...");

      const fileInfo = await uploadToCdn(uploadInfo);
      console.log("CDN upload ok, sending file message...");

      const fileResult = await pushFile(fileInfo, cred);
      console.log("file result:", fileResult);
      console.log("file push ok");
    }

    console.log("all done");
  } catch (e) {
    console.error("push failed:", e.message);
    process.exit(1);
  }
})();

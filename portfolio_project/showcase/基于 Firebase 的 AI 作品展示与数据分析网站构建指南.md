基于 Firebase 的 AI 作品展示与数据分析网站构建指南
1. 项目概述与技术选型
1.1 项目需求分析
基于用户需求，本项目需要构建一个综合性的 AI 作品展示平台，核心功能包括：
多类型 AI 作品管理：支持图片、视频、音乐等 AI 生成作品的上传、存储、分类和展示
用户交互系统：实现作品浏览量统计、点赞功能、评论系统等用户互动机制
数据分析功能：通过 Firebase Analytics 和自定义分析接口，提供作品数据统计和可视化展示
自动化内容处理：集成 n8n 工作流引擎，实现每日新闻采集、AI 视频生成和自动发布
薪资计算工具：开发独立的薪资计算程序，支持 Excel/CSV 导入导出并打包为 EXE 文件
电影数据爬虫：构建 IMDb Top 250 电影数据爬虫，数据存储到 MySQL 数据库进行分析
1.2 技术架构设计
整体技术架构采用模块化设计，各模块既相对独立又能协同工作：
模块
核心技术
主要功能
作品展示平台
Firebase Storage + Firestore + Web 前端
存储和展示 AI 生成作品
用户交互系统
Firebase Auth + Cloud Functions
实现认证、点赞、评论功能
数据分析
Firebase Analytics + Chart.js
统计作品数据并可视化展示
自动化流程
n8n + Node.js
定时采集新闻、生成视频、发布内容
薪资计算工具
Python + PyInstaller
独立的薪资计算程序
电影数据爬虫
Python + BeautifulSoup + MySQL
采集和分析电影数据

1.3 开发环境准备
开发环境配置要求：
操作系统：Windows 10/11 或 macOS（推荐 Windows 用于 EXE 打包）
开发工具：
VS Code（或 PyCharm）用于 Python 开发
Node.js v16+ 用于 Firebase 和 n8n
Git 用于版本控制
Python 依赖包：
pip install firebase-admin pandas numpy requests beautifulsoup4 sqlalchemy python-dotenv

Node.js 依赖包：
npm install -g firebase-tools

Firebase 项目准备：
创建 Firebase 项目，获取项目配置文件
启用 Firestore 数据库、Cloud Storage 存储、Firebase Analytics 分析
配置安全规则和索引
2. Firebase 基础配置与环境搭建
2.1 Firebase 项目创建与配置
创建 Firebase 项目：
访问Firebase 控制台，点击 "创建项目"
输入项目名称（如 "ai-art-gallery"），选择国家 / 地区，点击 "继续"
选择是否启用 Google Analytics（建议启用），点击 "创建项目"
等待项目创建完成，进入项目控制台
获取 Firebase 配置信息：
在 Firebase 控制台，点击项目概述中的 "添加应用"
选择 "Web" 平台，输入应用名称（如 "ai-art-gallery-web"）
点击 "注册应用"，获取 Web 应用的配置信息（firebaseConfig）
启用 Firebase 服务：
Firestore 数据库：在 Firebase 控制台左侧菜单中选择 "Firestore 数据库"，创建数据库（选择测试模式）
Cloud Storage 存储：在左侧菜单中选择 "Storage"，创建存储桶（默认配置即可）
Firebase Analytics 分析：在左侧菜单中选择 "Analytics"，启用分析功能
2.2 数据库结构设计
Firestore 数据库结构设计：
ai_art_gallery (数据库)
├── works (作品集合)
│   ├── work_1 (作品文档)
│   │   ├── id: "work_1"
│   │   ├── title: "AI Generated Landscape"
│   │   ├── description: "A beautiful landscape created by AI"
│   │   ├── type: "image"
│   │   ├── tags: ["landscape", "nature", "sunset"]
│   │   ├── views: 0
│   │   ├── likes: 0
│   │   ├── creator: "user_1"
│   │   └── createdAt: "2024-10-01T12:34:56Z"
│   └── ...
├── users (用户集合)
│   ├── user_1 (用户文档)
│   │   ├── id: "user_1"
│   │   ├── name: "John Doe"
│   │   ├── email: "john@example.com"
│   │   └── joinedAt: "2024-09-30T15:00:00Z"
│   └── ...
└── comments (评论集合)
    ├── comment_1 (评论文档)
    │   ├── id: "comment_1"
    │   ├── workId: "work_1"
    │   ├── userId: "user_1"
    │   ├── content: "Great work!"
    │   └── createdAt: "2024-10-01T12:35:00Z"
    └── ...

Cloud Storage 存储结构设计：
ai-art-gallery.appspot.com (存储桶)
├── images/ (图片文件夹)
│   ├── work_1.jpg
│   └── work_2.png
├── videos/ (视频文件夹)
│   ├── work_3.mp4
│   └── work_4.webm
└── audios/ (音频文件夹)
    ├── work_5.mp3
    └── work_6.wav

2.3 安全规则配置
Firestore 安全规则配置：
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    // 作品集合 - 所有人可读，认证用户可写
    match /works/{workId} {
      allow read: if true;
      allow write: if request.auth != null;
    }
    
    // 用户集合 - 仅用户本人可读可写
    match /users/{userId} {
      allow read, write: if request.auth.uid == userId;
    }
    
    // 评论集合 - 所有人可读，认证用户可写
    match /comments/{commentId} {
      allow read: if true;
      allow write: if request.auth != null;
    }
  }
}

Cloud Storage 安全规则配置：
rules_version = '2';
service firebase.storage {
  match /b/{bucket}/o {
    // 允许所有人读取文件
    match /{allPaths=**} {
      allow read: if true;
      // 仅认证用户可上传文件
      allow write: if request.auth != null;
    }
  }
}

3. 作品上传与展示功能开发
3.1 作品上传系统实现
作品上传 API 设计：
后端实现（Firebase Cloud Functions）：
// functions/index.js
const functions = require('firebase-functions');
const admin = require('firebase-admin');
admin.initializeApp();

// 处理作品上传的HTTP函数
exports.uploadWork = functions.https.onRequest(async (req, res) => {
  try {
    const { title, description, type, tags } = req.body;
    const file = req.files.file;
    
    // 验证必要参数
    if (!title || !description || !type || !tags || !file) {
      return res.status(400).send({ error: 'Missing required parameters' });
    }
    
    // 生成唯一的作品ID
    const workId = admin.firestore().collection('works').doc().id;
    
    // 存储文件到Cloud Storage
    const bucket = admin.storage().bucket();
    const filePath = `/${type}s/${workId}-${file.name}`;
    await bucket.upload(file.tempFilePath, {
      destination: filePath,
      metadata: {
        contentType: file.mimetype,
        metadata: {
          originalName: file.name
        }
      }
    });
    
    // 获取文件URL
    const [fileUrl] = await bucket.file(filePath).getSignedUrl({
      action: 'read',
      expires: '03-01-2030'
    });
    
    // 存储作品信息到Firestore
    await admin.firestore().collection('works').doc(workId).set({
      id: workId,
      title,
      description,
      type,
      tags: tags.split(','),
      views: 0,
      likes: 0,
      creator: req.auth.uid,
      createdAt: admin.firestore.FieldValue.serverTimestamp()
    });
    
    res.status(200).send({
      success: true,
      workId,
      fileUrl
    });
  } catch (error) {
    console.error('Upload work error:', error);
    res.status(500).send({ error: 'Server error' });
  }
});

前端作品上传组件实现：
<!-- upload-work.html -->
<!DOCTYPE html>
<html>
<head>
  <title>Upload AI Work</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
</head>
<body>
  <div class="container mt-4">
    <h2>Upload Your AI Work</h2>
    
    <form id="uploadForm" enctype="multipart/form-data">
      <div class="mb-3">
        <label for="title" class="form-label">Title</label>
        <input type="text" class="form-control" id="title" required>
      </div>
      
      <div class="mb-3">
        <label for="description" class="form-label">Description</label>
        <textarea class="form-control" id="description" rows="3" required></textarea>
      </div>
      
      <div class="mb-3">
        <label for="type" class="form-label">Type</label>
        <select class="form-control" id="type" required>
          <option value="image">Image</option>
          <option value="video">Video</option>
          <option value="audio">Audio</option>
        </select>
      </div>
      
      <div class="mb-3">
        <label for="tags" class="form-label">Tags (comma separated)</label>
        <input type="text" class="form-control" id="tags" required>
      </div>
      
      <div class="mb-3">
        <label for="file" class="form-label">File</label>
        <input type="file" class="form-control" id="file" required>
      </div>
      
      <button type="submit" class="btn btn-primary">Upload</button>
    </form>
    
    <div id="status" class="mt-3"></div>
  </div>

  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-app.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-auth.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-firestore.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-storage.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-functions.js"></script>

  <script>
    // 初始化Firebase
    const firebaseConfig = {
      apiKey: "YOUR_API_KEY",
      authDomain: "YOUR_AUTH_DOMAIN",
      projectId: "YOUR_PROJECT_ID",
      storageBucket: "YOUR_STORAGE_BUCKET",
      messagingSenderId: "YOUR_MESSAGING_SENDER_ID",
      appId: "YOUR_APP_ID"
    };
    firebase.initializeApp(firebaseConfig);
    
    // 作品上传处理
    document.getElementById('uploadForm').addEventListener('submit', async (e) => {
      e.preventDefault();
      
      const formData = new FormData();
      formData.append('title', document.getElementById('title').value);
      formData.append('description', document.getElementById('description').value);
      formData.append('type', document.getElementById('type').value);
      formData.append('tags', document.getElementById('tags').value);
      formData.append('file', document.getElementById('file').files[0]);
      
      try {
        const user = firebase.auth().currentUser;
        if (!user) {
          alert('Please sign in to upload works');
          return;
        }
        
        const token = await user.getIdToken();
        const response = await fetch(
          `https://us-central1-${firebaseConfig.projectId}.cloudfunctions.net/uploadWork`,
          {
            method: 'POST',
            body: formData,
            headers: {
              'Authorization': `Bearer ${token}`
            }
          }
        );
        
        const result = await response.json();
        if (result.success) {
          document.getElementById('status').innerHTML = 
            `<div class="alert alert-success">Work uploaded successfully! Work ID: ${result.workId}</div>`;
          document.getElementById('uploadForm').reset();
        } else {
          document.getElementById('status').innerHTML = 
            `<div class="alert alert-danger">${result.error}</div>`;
        }
      } catch (error) {
        console.error('Upload error:', error);
        document.getElementById('status').innerHTML = 
          `<div class="alert alert-danger">Upload failed. Please try again.</div>`;
      }
    });
  </script>
</body>
</html>

3.2 作品浏览与展示页面
作品列表页面实现：
<!-- works-list.html -->
<!DOCTYPE html>
<html>
<head>
  <title>AI Works Gallery</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
  <style>
    .work-card {
      margin: 10px;
      border: 1px solid #ddd;
      border-radius: 8px;
      overflow: hidden;
      display: inline-block;
    }
    
    .work-image {
      width: 200px;
      height: 150px;
      object-fit: cover;
    }
    
    .work-video {
      width: 200px;
      height: 150px;
    }
    
    .work-audio {
      width: 200px;
    }
  </style>
</head>
<body>
  <div class="container mt-4">
    <h2>AI Works Gallery</h2>
    
    <div id="worksContainer"></div>
    
    <div class="pagination mt-4" id="pagination"></div>
  </div>

  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-app.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-firestore.js"></script>
  <script>
    // 初始化Firebase
    const firebaseConfig = {
      ... // 同上传页面的配置
    };
    firebase.initializeApp(firebaseConfig);
    
    // 加载作品列表
    let currentPage = 1;
    const itemsPerPage = 20;
    
    async function loadWorks() {
      try {
        const worksRef = firebase.firestore().collection('works')
          .orderBy('createdAt', 'desc')
          .offset((currentPage - 1) * itemsPerPage)
          .limit(itemsPerPage);
        
        const snapshot = await worksRef.get();
        
        const worksContainer = document.getElementById('worksContainer');
        worksContainer.innerHTML = '';
        
        snapshot.forEach(doc => {
          const work = doc.data();
          const card = document.createElement('div');
          card.className = 'work-card';
          card.innerHTML = `
            <a href="work-details.html?id=${work.id}">
              ${work.type === 'image' ? 
                `<img src="${work.fileUrl}" alt="${work.title}" class="work-image">` :
                work.type === 'video' ? 
                  `<video controls class="work-video"><source src="${work.fileUrl}" type="video/mp4"></video>` :
                  `<audio controls class="work-audio"><source src="${work.fileUrl}" type="audio/mpeg"></source></audio>`
              }
              <div class="card-body">
                <h5 class="card-title">${work.title}</h5>
                <p class="card-text">${work.description}</p>
                <p class="card-text">Views: ${work.views}</p>
                <p class="card-text">Likes: ${work.likes}</p>
              </div>
            </a>
          `;
          worksContainer.appendChild(card);
        });
        
        // 加载分页
        const totalWorks = await firebase.firestore().collection('works').count().get();
        const totalPages = Math.ceil(totalWorks.data().count / itemsPerPage);
        
        const pagination = document.getElementById('pagination');
        pagination.innerHTML = '';
        
        for (let i = 1; i <= totalPages; i++) {
          const pageBtn = document.createElement('button');
          pageBtn.className = `btn btn-outline-primary ${i === currentPage ? 'active' : ''}`;
          pageBtn.textContent = i;
          pageBtn.addEventListener('click', () => {
            currentPage = i;
            loadWorks();
          });
          pagination.appendChild(pageBtn);
        }
      } catch (error) {
        console.error('Error loading works:', error);
      }
    }
    
    // 初始加载作品
    loadWorks();
  </script>
</body>
</html>

作品详情页面实现：
<!-- work-details.html -->
<!DOCTYPE html>
<html>
<head>
  <title>Work Details</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
</head>
<body>
  <div class="container mt-4">
    <div id="workDetail"></div>
    
    <div class="mt-4" id="commentsSection"></div>
    
    <div class="mt-4" id="commentForm"></div>
    
    <div class="mt-4" id="likeButton"></div>
  </div>

  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-app.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-auth.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-firestore.js"></script>
  <script>
    // 初始化Firebase
    const firebaseConfig = {
      ... // 同上传页面的配置
    };
    firebase.initializeApp(firebaseConfig);
    
    // 获取作品ID
    const urlParams = new URLSearchParams(window.location.search);
    const workId = urlParams.get('id');
    
    // 加载作品详情
    async function loadWorkDetails() {
      try {
        const workRef = firebase.firestore().collection('works').doc(workId);
        const workSnapshot = await workRef.get();
        
        if (!workSnapshot.exists) {
          alert('Work not found');
          return;
        }
        
        const work = workSnapshot.data();
        
        // 更新浏览量
        await workRef.update({
          views: work.views + 1
        });
        
        const workDetail = document.getElementById('workDetail');
        workDetail.innerHTML = `
          <h2>${work.title}</h2>
          <p>${work.description}</p>
          <p>Type: ${work.type}</p>
          <p>Tags: ${work.tags.join(', ')}</p>
          <p>Views: ${work.views + 1}</p>
          <p>Creator: ${work.creator}</p>
          <p>Created At: ${new Date(work.createdAt.toDate()).toLocaleString()}</p>
        `;
        
        // 显示作品内容
        const contentDiv = document.createElement('div');
        if (work.type === 'image') {
          const img = document.createElement('img');
          img.src = work.fileUrl;
          img.style.maxWidth = '100%';
          contentDiv.appendChild(img);
        } else if (work.type === 'video') {
          const video = document.createElement('video');
          video.controls = true;
          video.style.maxWidth = '100%';
          const source = document.createElement('source');
          source.src = work.fileUrl;
          source.type = 'video/mp4';
          video.appendChild(source);
          contentDiv.appendChild(video);
        } else if (work.type === 'audio') {
          const audio = document.createElement('audio');
          audio.controls = true;
          audio.style.maxWidth = '100%';
          const source = document.createElement('source');
          source.src = work.fileUrl;
          source.type = 'audio/mpeg';
          audio.appendChild(source);
          contentDiv.appendChild(audio);
        }
        workDetail.appendChild(contentDiv);
        
        // 加载评论
        loadComments(workId);
        
        // 显示点赞按钮
        showLikeButton(workId);
      } catch (error) {
        console.error('Error loading work details:', error);
      }
    }
    
    // 加载评论
    async function loadComments(workId) {
      try {
        const commentsRef = firebase.firestore().collection('comments')
          .where('workId', '==', workId)
          .orderBy('createdAt', 'asc');
        
        const commentsSnapshot = await commentsRef.get();
        
        const commentsSection = document.getElementById('commentsSection');
        commentsSection.innerHTML = '<h3>Comments</h3>';
        
        commentsSnapshot.forEach(doc => {
          const comment = doc.data();
          commentsSection.innerHTML += `
            <div class="card mb-2">
              <div class="card-body">
                <h5 class="card-title">${comment.author}</h5>
                <p class="card-text">${comment.content}</p>
                <p class="card-text text-muted">${new Date(comment.createdAt.toDate()).toLocaleString()}</p>
              </div>
            </div>
          `;
        });
      } catch (error) {
        console.error('Error loading comments:', error);
      }
    }
    
    // 显示点赞按钮
    async function showLikeButton(workId) {
      const user = firebase.auth().currentUser;
      const likeButton = document.getElementById('likeButton');
      
      if (user) {
        // 检查用户是否已经点赞
        const userLikesRef = firebase.firestore().collection('users')
          .doc(user.uid)
          .collection('likes')
          .doc(workId);
        
        const likeSnapshot = await userLikesRef.get();
        
        likeButton.innerHTML = `
          <button class="btn btn-primary ${likeSnapshot.exists ? 'active' : ''}" 
                  onclick="toggleLike('${workId}', '${user.uid}')">
            ${likeSnapshot.exists ? 'Unlike' : 'Like'}
          </button>
          <span id="likeCount">${(await getLikeCount(workId))}</span> likes
        `;
      } else {
        likeButton.innerHTML = `
          <button class="btn btn-primary" disabled>
            Like (Login required)
          </button>
          <span id="likeCount">${(await getLikeCount(workId))}</span> likes
        `;
      }
    }
    
    // 切换点赞状态
    async function toggleLike(workId, userId) {
      try {
        const userLikesRef = firebase.firestore().collection('users')
          .doc(userId)
          .collection('likes')
          .doc(workId);
        
        const likeSnapshot = await userLikesRef.get();
        
        if (likeSnapshot.exists) {
          // 取消点赞
          await userLikesRef.delete();
          await firebase.firestore().collection('works').doc(workId).update({
            likes: firebase.firestore.FieldValue.increment(-1)
          });
        } else {
          // 点赞
          await userLikesRef.set({
            workId: workId,
            userId: userId,
            createdAt: firebase.firestore.FieldValue.serverTimestamp()
          });
          await firebase.firestore().collection('works').doc(workId).update({
            likes: firebase.firestore.FieldValue.increment(1)
          });
        }
        
        showLikeButton(workId);
      } catch (error) {
        console.error('Error toggling like:', error);
      }
    }
    
    // 获取点赞数
    async function getLikeCount(workId) {
      const likesRef = firebase.firestore().collection('users')
        .where('likes.workId', '==', workId);
      const snapshot = await likesRef.get();
      return snapshot.size;
    }
    
    // 初始加载作品详情
    loadWorkDetails();
  </script>
</body>
</html>

4. 数据分析功能开发
4.1 作品数据统计与可视化
数据分析页面实现：
<!-- analytics.html -->
<!DOCTYPE html>
<html>
<head>
  <title>Works Analytics</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
  <div class="container mt-4">
    <h2>Works Analytics Dashboard</h2>
    
    <div class="row">
      <div class="col-md-6">
        <canvas id="worksByTypeChart"></canvas>
      </div>
      <div class="col-md-6">
        <canvas id="topWorksChart"></canvas>
      </div>
    </div>
    
    <div class="row mt-4">
      <div class="col-md-12">
        <canvas id="worksTrendChart"></canvas>
      </div>
    </div>
    
    <div class="row mt-4">
      <div class="col-md-12">
        <table class="table table-striped" id="worksTable">
          <thead>
            <tr>
              <th>Title</th>
              <th>Type</th>
              <th>Views</th>
              <th>Likes</th>
              <th>Created At</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </div>

  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-app.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-firestore.js"></script>
  <script>
    // 初始化Firebase
    const firebaseConfig = {
      ... // 同上传页面的配置
    };
    firebase.initializeApp(firebaseConfig);
    
    // 绘制作品类型分布图表
    async function drawWorksByTypeChart() {
      try {
        const worksRef = firebase.firestore().collection('works');
        const snapshot = await worksRef.get();
        
        const typeCounts = {
          image: 0,
          video: 0,
          audio: 0
        };
        
        snapshot.forEach(doc => {
          const work = doc.data();
          if (work.type in typeCounts) {
            typeCounts[work.type]++;
          }
        });
        
        const ctx = document.getElementById('worksByTypeChart').getContext('2d');
        new Chart(ctx, {
          type: 'pie',
          data: {
            labels: Object.keys(typeCounts),
            datasets: [{
              data: Object.values(typeCounts),
              backgroundColor: ['#ff6b6b', '#4ecdc4', '#45b7d1']
            }]
          },
          options: {
            responsive: true,
            title: {
              display: true,
              text: 'Works by Type Distribution'
            }
          }
        });
      } catch (error) {
        console.error('Error drawing works by type chart:', error);
      }
    }
    
    // 绘制热门作品图表
    async function drawTopWorksChart() {
      try {
        const worksRef = firebase.firestore().collection('works')
          .orderBy('views', 'desc')
          .limit(10);
        
        const snapshot = await worksRef.get();
        
        const titles = [];
        const views = [];
        
        snapshot.forEach(doc => {
          const work = doc.data();
          titles.push(work.title);
          views.push(work.views);
        });
        
        const ctx = document.getElementById('topWorksChart').getContext('2d');
        new Chart(ctx, {
          type: 'bar',
          data: {
            labels: titles,
            datasets: [{
              label: 'Views',
              data: views,
              backgroundColor: '#ff6b6b'
            }]
          },
          options: {
            responsive: true,
            title: {
              display: true,
              text: 'Top 10 Most Viewed Works'
            },
            scales: {
              y: {
                beginAtZero: true
              }
            }
          }
        });
      } catch (error) {
        console.error('Error drawing top works chart:', error);
      }
    }
    
    // 绘制作品趋势图表
    async function drawWorksTrendChart() {
      try {
        const worksRef = firebase.firestore().collection('works')
          .orderBy('createdAt', 'asc');
        
        const snapshot = await worksRef.get();
        
        const dates = [];
        const counts = [];
        
        snapshot.forEach(doc => {
          const work = doc.data();
          const date = new Date(work.createdAt.toDate());
          const key = date.toISOString().split('T')[0];
          
          const index = dates.indexOf(key);
          if (index === -1) {
            dates.push(key);
            counts.push(1);
          } else {
            counts[index]++;
          }
        });
        
        const ctx = document.getElementById('worksTrendChart').getContext('2d');
        new Chart(ctx, {
          type: 'line',
          data: {
            labels: dates,
            datasets: [{
              label: 'Works Created',
              data: counts,
              borderColor: '#4ecdc4',
              fill: false
            }]
          },
          options: {
            responsive: true,
            title: {
              display: true,
              text: 'Works Creation Trend'
            }
          }
        });
      } catch (error) {
        console.error('Error drawing works trend chart:', error);
      }
    }
    
    // 加载作品数据表格
    async function loadWorksTable() {
      try {
        const worksRef = firebase.firestore().collection('works')
          .orderBy('createdAt', 'desc')
          .limit(20);
        
        const snapshot = await worksRef.get();
        
        const tableBody = document.getElementById('worksTable').getElementsByTagName('tbody')[0];
        tableBody.innerHTML = '';
        
        snapshot.forEach(doc => {
          const work = doc.data();
          tableBody.innerHTML += `
            <tr>
              <td><a href="work-details.html?id=${work.id}">${work.title}</a></td>
              <td>${work.type}</td>
              <td>${work.views}</td>
              <td>${work.likes}</td>
              <td>${new Date(work.createdAt.toDate()).toLocaleString()}</td>
            </tr>
          `;
        });
      } catch (error) {
        console.error('Error loading works table:', error);
      }
    }
    
    // 初始化所有图表和表格
    document.addEventListener('DOMContentLoaded', async () => {
      await drawWorksByTypeChart();
      await drawTopWorksChart();
      await drawWorksTrendChart();
      await loadWorksTable();
    });
  </script>
</body>
</html>

4.2 用户行为分析系统
用户行为数据收集实现：
// 监听用户登录事件
firebase.auth().onAuthStateChanged(user => {
  if (user) {
    // 用户登录成功，记录登录事件
    const loginEvent = {
      eventType: 'user_login',
      userId: user.uid,
      timestamp: firebase.firestore.FieldValue.serverTimestamp()
    };
    firebase.firestore().collection('userEvents').add(loginEvent);
  }
});

// 监听作品浏览事件
function trackWorkView(workId) {
  const viewEvent = {
    eventType: 'work_view',
    workId: workId,
    userId: firebase.auth().currentUser?.uid || 'anonymous',
    timestamp: firebase.firestore.FieldValue.serverTimestamp()
  };
  firebase.firestore().collection('userEvents').add(viewEvent);
}

// 监听点赞事件
function trackLikeEvent(workId, userId) {
  const likeEvent = {
    eventType: 'work_like',
    workId: workId,
    userId: userId,
    timestamp: firebase.firestore.FieldValue.serverTimestamp()
  };
  firebase.firestore().collection('userEvents').add(likeEvent);
}

// 监听评论事件
function trackCommentEvent(workId, userId) {
  const commentEvent = {
    eventType: 'work_comment',
    workId: workId,
    userId: userId,
    timestamp: firebase.firestore.FieldValue.serverTimestamp()
  };
  firebase.firestore().collection('userEvents').add(commentEvent);
}

用户行为分析页面实现：
<!-- user-analytics.html -->
<!DOCTYPE html>
<html>
<head>
  <title>User Behavior Analytics</title>
  <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css">
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
</head>
<body>
  <div class="container mt-4">
    <h2>User Behavior Analytics</h2>
    
    <div class="row">
      <div class="col-md-6">
        <canvas id="userActivityChart"></canvas>
      </div>
      <div class="col-md-6">
        <canvas id="workEngagementChart"></canvas>
      </div>
    </div>
    
    <div class="row mt-4">
      <div class="col-md-12">
        <table class="table table-striped" id="userEventsTable">
          <thead>
            <tr>
              <th>User ID</th>
              <th>Event Type</th>
              <th>Work ID</th>
              <th>Timestamp</th>
            </tr>
          </thead>
          <tbody></tbody>
        </table>
      </div>
    </div>
  </div>

  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-app.js"></script>
  <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-firestore.js"></script>
  <script>
    // 初始化Firebase
    const firebaseConfig = {
      ... // 同上传页面的配置
    };
    firebase.initializeApp(firebaseConfig);
    
    // 绘制用户活动图表
    async function drawUserActivityChart() {
      try {
        const eventsRef = firebase.firestore().collection('userEvents')
          .where('eventType', 'in', ['user_login', 'work_view', 'work_like', 'work_comment']);
        
        const snapshot = await eventsRef.get();
        
        const eventCounts = {
          user_login: 0,
          work_view: 0,
          work_like: 0,
          work_comment: 0
        };
        
        snapshot.forEach(doc => {
          const event = doc.data();
          if (event.eventType in eventCounts) {
            eventCounts[event.eventType]++;
          }
        });
        
        const ctx = document.getElementById('userActivityChart').getContext('2d');
        new Chart(ctx, {
          type: 'pie',
          data: {
            labels: ['Login', 'View', 'Like', 'Comment'],
            datasets: [{
              data: Object.values(eventCounts),
              backgroundColor: ['#ff6b6b', '#4ecdc4', '#45b7d1', '#96ceb4']
            }]
          },
          options: {
            responsive: true,
            title: {
              display: true,
              text: 'User Activity Distribution'
            }
          }
        });
      } catch (error) {
        console.error('Error drawing user activity chart:', error);
      }
    }
    
    // 绘制作品参与度图表
    async function drawWorkEngagementChart() {
      try {
        const worksRef = firebase.firestore().collection('works')
          .orderBy('views', 'desc')
          .limit(10);
        
        const snapshot = await worksRef.get();
        
        const workIds = [];
        const engagementScores = [];
        
        snapshot.forEach(async doc => {
          const work = doc.data();
          workIds.push(work.title);
          
          // 计算参与度得分：浏览量*0.4 + 点赞数*0.3 + 评论数*0.3
          const commentsCount = await getCommentsCount(work.id);
          const engagementScore = work.views * 0.4 + work.likes * 0.3 + commentsCount * 0.3;
          engagementScores.push(engagementScore);
        });
        
        const ctx = document.getElementById('workEngagementChart').getContext('2d');
        new Chart(ctx, {
          type: 'bar',
          data: {
            labels: workIds,
            datasets: [{
              label: 'Engagement Score',
              data: engagementScores,
              backgroundColor: '#ff6b6b'
            }]
          },
          options: {
            responsive: true,
            title: {
              display: true,
              text: 'Top 10 Works by Engagement Score'
            },
            scales: {
              y: {
                beginAtZero: true
              }
            }
          }
        });
      } catch (error) {
        console.error('Error drawing work engagement chart:', error);
      }
    }
    
    // 获取评论数
    async function getCommentsCount(workId) {
      const commentsRef = firebase.firestore().collection('comments')
        .where('workId', '==', workId);
      const snapshot = await commentsRef.get();
      return snapshot.size;
    }
    
    // 加载用户事件表格
    async function loadUserEventsTable() {
      try {
        const eventsRef = firebase.firestore().collection('userEvents')
          .orderBy('timestamp', 'desc')
          .limit(20);
        
        const snapshot = await eventsRef.get();
        
        const tableBody = document.getElementById('userEventsTable').getElementsByTagName('tbody')[0];
        tableBody.innerHTML = '';
        
        snapshot.forEach(doc => {
          const event = doc.data();
          tableBody.innerHTML += `
            <tr>
              <td>${event.userId}</td>
              <td>${event.eventType}</td>
              <td><a href="work-details.html?id=${event.workId}">${event.workId}</a></td>
              <td>${new Date(event.timestamp.toDate()).toLocaleString()}</td>
            </tr>
          `;
        });
      } catch (error) {
        console.error('Error loading user events table:', error);
      }
    }
    
    // 初始化所有图表和表格
    document.addEventListener('DOMContentLoaded', async () => {
      await drawUserActivityChart();
      await drawWorkEngagementChart();
      await loadUserEventsTable();
    });
  </script>
</body>
</html>

5. 自动化内容处理与发布
5.1 n8n 工作流引擎集成
n8n 安装与配置：
下载 n8n：访问n8n 官网下载适合你操作系统的版本
启动 n8n：运行下载的可执行文件，访问http://localhost:5678
配置 n8n：创建账户并登录，配置必要的集成（如 Google Drive、YouTube、Firebase 等）
作品数据同步工作流：
创建一个定时运行的 n8n 工作流，用于将 Firebase 中的作品数据同步到其他平台：
触发器节点：使用 "定时触发器" 节点，设置为每天凌晨 2 点运行
Firebase 读取节点：配置 Firebase 节点，从 Firestore 读取前一天新增的作品
数据处理节点：使用 "JavaScript 代码" 节点，处理作品数据格式
平台发布节点：
YouTube 发布节点：将视频作品发布到 YouTube 频道
Google Drive 节点：将作品备份到 Google Drive
社交媒体发布节点（可选）：将作品发布到 Twitter、Instagram 等平台
5.2 每日热点新闻采集与 AI 视频生成
新闻采集工作流：
创建一个 n8n 工作流，用于每日采集热点新闻并生成 AI 视频：
新闻采集节点：
使用 "HTTP 请求" 节点，从多个新闻 API（如 NewsAPI、Google News 等）获取热点新闻
使用 "RSS/Atom" 节点，从新闻网站 RSS 源获取新闻
数据处理节点：
使用 "JavaScript 代码" 节点，清洗和整理新闻数据
使用 "JSON 解析" 节点，解析新闻内容
AI 内容生成节点：
使用 "OpenAI" 节点，生成新闻摘要和视频脚本
使用 "AI 图像生成" 节点（如 DALL-E、Stable Diffusion），生成视频封面图
视频制作节点：
使用 "视频合成" 节点（如 FFmpeg），将文字、图片、音频合成为视频
使用 "音频合成" 节点，生成视频旁白
发布节点：
使用 "YouTube 上传" 节点，将生成的视频发布到 YouTube
使用 "Firebase 存储" 节点，将视频存储到 Firebase Storage
使用 "社交媒体发布" 节点，将视频分享到其他平台
n8n 工作流配置示例：
[Cron Trigger] -> [HTTP Request: NewsAPI] -> [JavaScript: Process News] -> 
[OpenAI: Summarize News] -> [OpenAI: Generate Script] -> [DALL-E: Generate Thumbnail] ->
[FFmpeg: Create Video] -> [YouTube Upload] -> [Firebase Storage: Save Video]

5.3 自动发布系统实现
Firebase Cloud Functions 实现自动发布：
// functions/index.js
const functions = require('firebase-functions');
const admin = require('firebase-admin');
admin.initializeApp();

// 监听新作品上传事件并自动发布到社交媒体
exports.autoPublishNewWork = functions.firestore
  .document('works/{workId}')
  .onCreate(async (snap, context) => {
    try {
      const work = snap.data();
      
      // 只处理视频类型的作品（因为视频适合自动发布）
      if (work.type !== 'video') {
        return;
      }
      
      // 获取作品文件URL
      const bucket = admin.storage().bucket();
      const filePath = `videos/${work.id}-${work.title}`;
      const [fileUrl] = await bucket.file(filePath).getSignedUrl({
        action: 'read',
        expires: '03-01-2030'
      });
      
      // 生成社交媒体发布内容
      const postContent = `Check out this awesome AI-generated video: ${work.title}\n\n${work.description}\n\n#AIArt #VideoArt`;
      
      // 调用社交媒体发布API（需要实现具体的发布逻辑）
      await publishToSocialMedia(work.title, fileUrl, postContent);
      
      console.log('Auto-publish successful for work:', work.id);
    } catch (error) {
      console.error('Auto-publish failed:', error);
    }
  });

// 社交媒体发布函数（示例实现）
async function publishToSocialMedia(title, videoUrl, description) {
  // 实现具体的社交媒体发布逻辑
  // 可以使用各个平台的官方SDK或API
  console.log('Publishing to social media...');
  console.log('Title:', title);
  console.log('Video URL:', videoUrl);
  console.log('Description:', description);
}

社交媒体发布 API 实现：
// 社交媒体发布工具模块
const Twitter = require('twitter-lite');
const instagram = require('instagram-private-api');

// Twitter发布函数
async function tweet(videoUrl, description) {
  const client = new Twitter({
    consumer_key: process.env.TWITTER_CONSUMER_KEY,
    consumer_secret: process.env.TWITTER_CONSUMER_SECRET,
    access_token_key: process.env.TWITTER_ACCESS_TOKEN_KEY,
    access_token_secret: process.env.TWITTER_ACCESS_TOKEN_SECRET
  });
  
  await client.post('statuses/update', {
    status: description,
    media_url: videoUrl
  });
}

// Instagram发布函数
async function postToInstagram(videoUrl, description) {
  const client = new instagram.Client({
    username: process.env.INSTAGRAM_USERNAME,
    password: process.env.INSTAGRAM_PASSWORD
  });
  
  await client.login();
  await client.photo.upload({
    file: videoUrl,
    caption: description
  });
}

6. 薪资计算工具开发
6.1 Python 薪资计算核心逻辑
薪资计算模块实现：
# salary_calculator.py
import pandas as pd
import numpy as np

class SalaryCalculator:
    def __init__(self):
        # 配置薪资计算参数（可从配置文件读取）
        self.config = {
            "basic_salary": 5000,  # 基本工资
            "overtime_rate": 1.5,  # 加班费系数
            "social_insurance_rate": 0.15,  # 社保费率
            "personal_income_tax_rates": [  # 个人所得税税率表
                {"range": (0, 3000), "rate": 0.03, "quick_deduction": 0},
                {"range": (3000, 12000), "rate": 0.1, "quick_deduction": 210},
                {"range": (12000, 25000), "rate": 0.2, "quick_deduction": 1410},
                {"range": (25000, 35000), "rate": 0.25, "quick_deduction": 2660},
                {"range": (35000, 55000), "rate": 0.3, "quick_deduction": 4410},
                {"range": (55000, 80000), "rate": 0.35, "quick_deduction": 7160},
                {"range": (80000, float('inf')), "rate": 0.45, "quick_deduction": 15160}
            ]
        }
    
    def calculate_salary(self, employee_data):
        """计算员工薪资"""
        # 基础薪资计算
        basic_salary = self.config["basic_salary"]
        
        # 加班费计算（假设每小时50元）
        overtime_pay = employee_data["overtime_hours"] * 50 * self.config["overtime_rate"]
        
        # 应发工资
        gross_salary = basic_salary + overtime_pay
        
        # 社保计算
        social_insurance = gross_salary * self.config["social_insurance_rate"]
        
        # 个人所得税计算
        taxable_income = gross_salary - social_insurance - 5000  # 起征点5000元
        personal_income_tax = self.calculate_personal_income_tax(taxable_income)
        
        # 实发工资
        net_salary = gross_salary - social_insurance - personal_income_tax
        
        return {
            "employee_id": employee_data["employee_id"],
            "employee_name": employee_data["employee_name"],
            "basic_salary": basic_salary,
            "overtime_hours": employee_data["overtime_hours"],
            "overtime_pay": overtime_pay,
            "gross_salary": gross_salary,
            "social_insurance": social_insurance,
            "personal_income_tax": personal_income_tax,
            "net_salary": net_salary
        }
    
    def calculate_personal_income_tax(self, taxable_income):
        """计算个人所得税"""
        if taxable_income <= 0:
            return 0
        
        for tax_rate in self.config["personal_income_tax_rates"]:
            if tax_rate["range"][0] < taxable_income <= tax_rate["range"][1]:
                return taxable_income * tax_rate["rate"] - tax_rate["quick_deduction"]
        return 0
    
    def process_excel(self, input_file, output_file):
        """处理Excel文件进行薪资计算"""
        # 读取Excel文件
        df = pd.read_excel(input_file, sheet_name="员工考勤")
        
        # 计算薪资
        results = []
        for _, row in df.iterrows():
            employee_data = {
                "employee_id": row["员工编号"],
                "employee_name": row["员工姓名"],
                "overtime_hours": row["加班时长(小时)"]
            }
            result = self.calculate_salary(employee_data)
            results.append(result)
        
        # 转换为DataFrame
        result_df = pd.DataFrame(results)
        
        # 保存结果到Excel
        with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
            result_df.to_excel(writer, sheet_name="薪资计算结果", index=False)
        
        return result_df
    
    def process_csv(self, input_file, output_file):
        """处理CSV文件进行薪资计算"""
        # 读取CSV文件
        df = pd.read_csv(input_file)
        
        # 计算薪资
        results = []
        for _, row in df.iterrows():
            employee_data = {
                "employee_id": row["employee_id"],
                "employee_name": row["employee_name"],
                "overtime_hours": row["overtime_hours"]
            }
            result = self.calculate_salary(employee_data)
            results.append(result)
        
        # 转换为DataFrame
        result_df = pd.DataFrame(results)
        
        # 保存结果到CSV
        result_df.to_csv(output_file, index=False)
        
        return result_df

6.2 Excel/CSV 导入导出功能
文件处理模块实现：
# file_handler.py
import pandas as pd

class FileHandler:
    @staticmethod
    def read_excel(file_path):
        """读取Excel文件"""
        try:
            df = pd.read_excel(file_path, sheet_name="员工考勤")
            return df
        except Exception as e:
            print(f"读取Excel文件失败: {e}")
            return None
    
    @staticmethod
    def read_csv(file_path):
        """读取CSV文件"""
        try:
            df = pd.read_csv(file_path)
            return df
        except Exception as e:
            print(f"读取CSV文件失败: {e}")
            return None
    
    @staticmethod
    def write_excel(dataframe, output_file):
        """写入Excel文件"""
        try:
            with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
                dataframe.to_excel(writer, sheet_name="薪资计算结果", index=False)
            print(f"薪资计算结果已保存到: {output_file}")
            return True
        except Exception as e:
            print(f"写入Excel文件失败: {e}")
            return False
    
    @staticmethod
    def write_csv(dataframe, output_file):
        """写入CSV文件"""
        try:
            dataframe.to_csv(output_file, index=False)
            print(f"薪资计算结果已保存到: {output_file}")
            return True
        except Exception as e:
            print(f"写入CSV文件失败: {e}")
            return False

6.3 打包为可执行文件
使用 PyInstaller 打包：
安装 PyInstaller：
pip install pyinstaller

创建打包脚本build_exe.py：
# build_exe.py
import os
import shutil
import PyInstaller.__main__

def build_salary_calculator_exe():
    """构建薪资计算程序的可执行文件"""
    
    # 清理之前的构建结果
    if os.path.exists('dist'):
        shutil.rmtree('dist')
    if os.path.exists('build'):
        shutil.rmtree('build')
    
    # 设置打包选项
    options = [
        'salary_calculator.py',
        '--onefile',  # 打包为单个可执行文件
        '--windowed',  # 不显示控制台窗口
        '--icon=icon.ico',  # 设置程序图标
        '--name=SalaryCalculator',  # 设置程序名称
        '--add-data=config.json;.',  # 添加配置文件
        '--add-data=template.xlsx;.'  # 添加模板文件
    ]
    
    # 执行打包
    PyInstaller.__main__.run(options)
    
    # 复制必要的文件到dist目录
    shutil.copy('config.json', 'dist/config.json')
    shutil.copy('template.xlsx', 'dist/template.xlsx')
    
    print("打包完成！可执行文件位于dist目录下")

if __name__ == '__main__':
    build_salary_calculator_exe()

执行打包命令：
python build_exe.py

图形化界面实现（可选）：
# gui.py
import tkinter as tk
from tkinter import filedialog, messagebox
import pandas as pd
from salary_calculator import SalaryCalculator
from file_handler import FileHandler

class SalaryCalculatorGUI:
    def __init__(self, master):
        self.master = master
        self.master.title("薪资计算程序")
        self.master.geometry("600x400")
        
        self.calculator = SalaryCalculator()
        
        # 创建界面元素
        self.create_widgets()
    
    def create_widgets(self):
        # 文件选择区域
        self.file_frame = tk.Frame(self.master)
        self.file_frame.pack(pady=20)
        
        self.input_label = tk.Label(self.file_frame, text="选择输入文件:")
        self.input_label.pack(side=tk.LEFT)
        
        self.input_entry = tk.Entry(self.file_frame, width=40)
        self.input_entry.pack(side=tk.LEFT)
        
        self.browse_button = tk.Button(self.file_frame, text="浏览", command=self.browse_input_file)
        self.browse_button.pack(side=tk.LEFT)
        
        # 输出文件区域
        self.output_frame = tk.Frame(self.master)
        self.output_frame.pack(pady=10)
        
        self.output_label = tk.Label(self.output_frame, text="选择输出文件:")
        self.output_label.pack(side=tk.LEFT)
        
        self.output_entry = tk.Entry(self.output_frame, width=40)
        self.output_entry.pack(side=tk.LEFT)
        
        self.output_browse_button = tk.Button(self.output_frame, text="浏览", command=self.browse_output_file)
        self.output_browse_button.pack(side=tk.LEFT)
        
        # 计算按钮
        self.calculate_button = tk.Button(self.master, text="计算薪资", command=self.calculate_salary, 
                                         width=20, height=2, font=("Arial", 12, "bold"))
        self.calculate_button.pack(pady=20)
        
        # 状态显示区域
        self.status_label = tk.Label(self.master, text="等待操作...", fg="blue")
        self.status_label.pack(pady=10)
        
        # 版本信息
        self.version_label = tk.Label(self.master, text="版本: 1.0.0", fg="gray", font=("Arial", 9))
        self.version_label.pack(side=tk.BOTTOM, pady=5)
    
    def browse_input_file(self):
        """浏览输入文件"""
        file_path = filedialog.askopenfilename(
            title="选择输入文件",
            filetypes=[("Excel文件", "*.xlsx"), ("CSV文件", "*.csv")]
        )
        if file_path:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, file_path)
    
    def browse_output_file(self):
        """浏览输出文件"""
        file_path = filedialog.asksaveasfilename(
            title="选择输出文件",
            defaultextension=".xlsx",
            filetypes=[("Excel文件", "*.xlsx"), ("CSV文件", "*.csv")]
        )
        if file_path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, file_path)
    
    def calculate_salary(self):
        """执行薪资计算"""
        input_file = self.input_entry.get()
        output_file = self.output_entry.get()
        
        if not input_file or not output_file:
            messagebox.showerror("错误", "请选择输入文件和输出文件")
            return
        
        # 读取输入文件
        if input_file.endswith('.xlsx'):
            df = FileHandler.read_excel(input_file)
        elif input_file.endswith('.csv'):
            df = FileHandler.read_csv(input_file)
        else:
            messagebox.showerror("错误", "不支持的文件格式")
            return
        
        if df is None:
            return
        
        # 计算薪资
        results = []
        for _, row in df.iterrows():
            employee_data = {
                "employee_id": row["员工编号"],
                "employee_name": row["员工姓名"],
                "overtime_hours": row["加班时长(小时)"]
            }
            result = self.calculator.calculate_salary(employee_data)
            results.append(result)
        
        result_df = pd.DataFrame(results)
        
        # 保存结果
        if output_file.endswith('.xlsx'):
            success = FileHandler.write_excel(result_df, output_file)
        elif output_file.endswith('.csv'):
            success = FileHandler.write_csv(result_df, output_file)
        
        if success:
            messagebox.showinfo("成功", "薪资计算完成！")
        else:
            messagebox.showerror("错误", "薪资计算失败！")

if __name__ == '__main__':
    root = tk.Tk()
    app = SalaryCalculatorGUI(root)
    root.mainloop()

7. 电影数据爬虫与 MySQL 分析
7.1 IMDb 电影数据爬虫实现
电影数据爬虫实现：
# imdb_scraper.py
import requests
from bs4 import BeautifulSoup
import pandas as pd

class IMDbScraper:
    def __init__(self):
        self.base_url = "https://www.imdb.com"
        self.top_250_url = f"{self.base_url}/chart/top"
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }
    
    def scrape_top_250_movies(self):
        """爬取IMDb Top 250电影数据"""
        try:
            response = requests.get(self.top_250_url, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "lxml")
            
            # 找到电影列表
            movie_list = soup.find("tbody", class_="lister-list").find_all("tr")
            
            movies_data = []
            
            for i, movie in enumerate(movie_list, 1):
                # 电影标题
                title = movie.find("td", class_="titleColumn").find("a").text
                
                # 年份
                year = movie.find("td", class_="titleColumn").find("span", class_="secondaryInfo").text.strip("()")
                
                # 评分
                rating = movie.find("td", class_="ratingColumn").find("strong").text
                
                # 链接
                link = f"{self.base_url}{movie.find('td', class_='titleColumn').find('a')['href']}"
                
                movies_data.append({
                    "rank": i,
                    "title": title,
                    "year": year,
                    "rating": rating,
                    "link": link
                })
            
            return pd.DataFrame(movies_data)
        
        except Exception as e:
            print(f"爬取失败: {e}")
            return None
    
    def get_movie_details(self, movie_url):
        """获取电影详细信息"""
        try:
            response = requests.get(movie_url, headers=self.headers)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.text, "lxml")
            
            # 导演
            director = soup.find("div", class_="sc-8c396aa2-2").find("a").text
            
            # 演员（最多5个）
            actors = []
            for actor in soup.find_all("div", class_="sc-8c396aa2-2")[1:6]:
                actors.append(actor.find("a").text)
            
            # 时长
            runtime = soup.find("div", class_="sc-8c396aa2-2").find_next("div").text.strip()
            
            # 类型
            genres = [genre.text for genre in soup.find_all("span", class_="ipc-chip__text")]
            
            # 简介
            plot = soup.find("span", class_="sc-16ede01-2").text
            
            return {
                "director": director,
                "actors": ", ".join(actors),
                "runtime": runtime,
                "genres": ", ".join(genres),
                "plot": plot
            }
        
        except Exception as e:
            print(f"获取电影详情失败: {e}")
            return None

# 示例使用
if __name__ == "__main__":
    scraper = IMDbScraper()
    top_250_df = scraper.scrape_top_250_movies()
    
    if top_250_df is not None:
        print("IMDb Top 250 电影列表:")
        print(top_250_df.to_string(index=False))
        
        # 保存到CSV
        top_250_df.to_csv("imdb_top_250.csv", index=False)
        print("\n数据已保存到 imdb_top_250.csv")
        
        # 获取前5部电影的详细信息
        print("\n获取前5部电影的详细信息...")
        for i in range(5):
            movie_url = top_250_df.iloc[i]["link"]
            details = scraper.get_movie_details(movie_url)
            if details:
                print(f"\n{top_250_df.iloc[i]['title']} ({top_250_df.iloc[i]['year']}):")
                print(f"  导演: {details['director']}")
                print(f"  演员: {details['actors']}")
                print(f"  时长: {details['runtime']}")
                print(f"  类型: {details['genres']}")
                print(f"  简介: {details['plot']}")

7.2 MySQL 数据库设计与数据存储
MySQL 数据库设计：
-- 创建电影数据库
CREATE DATABASE IF NOT EXISTS movie_analysis;
USE movie_analysis;

-- 创建电影表
CREATE TABLE IF NOT EXISTS movies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    rank INT NOT NULL,
    title VARCHAR(255) NOT NULL,
    year INT NOT NULL,
    rating FLOAT NOT NULL,
    link VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 创建电影详情表
CREATE TABLE IF NOT EXISTS movie_details (
    movie_id INT PRIMARY KEY,
    director VARCHAR(255) NOT NULL,
    actors TEXT NOT NULL,
    runtime VARCHAR(20) NOT NULL,
    genres VARCHAR(255) NOT NULL,
    plot TEXT NOT NULL,
    FOREIGN KEY (movie_id) REFERENCES movies(id) ON DELETE CASCADE
);

-- 创建电影评分统计表
CREATE TABLE IF NOT EXISTS rating_stats (
    year INT NOT NULL,
    avg_rating FLOAT NOT NULL,
    total_movies INT NOT NULL,
    PRIMARY KEY (year)
);

-- 创建电影类型统计表
CREATE TABLE IF NOT EXISTS genre_stats (
    genre VARCHAR(50) NOT NULL,
    total_movies INT NOT NULL,
    avg_rating FLOAT NOT NULL,
    PRIMARY KEY (genre)
);

数据存储实现：
# mysql_connector.py
import mysql.connector
from mysql.connector import Error
import pandas as pd

class MySQLConnector:
    def __init__(self, host, user, password, database):
        self.connection = None
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        
        try:
            self.connection = mysql.connector.connect(
                host=host,
                user=user,
                password=password,
                database=database
            )
            if self.connection.is_connected():
                print("已成功连接到MySQL数据库")
        except Error as e:
            print(f"连接MySQL数据库失败: {e}")
    
    def __del__(self):
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("已关闭MySQL连接")
    
    def insert_movies(self, movies_df):
        """插入电影数据"""
        try:
            cursor = self.connection.cursor()
            
            # 批量插入电影数据
            insert_query = """
                INSERT INTO movies (rank, title, year, rating, link)
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                    title = VALUES(title),
                    year = VALUES(year),
                    rating = VALUES(rating),
                    link = VALUES(link)
            """
            
            movies_data = []
            for _, row in movies_df.iterrows():
                movies_data.append((
                    row["rank"],
                    row["title"],
                    row["year"],
                    row["rating"],
                    row["link"]
                ))
            
            cursor.executemany(insert_query, movies_data)
            self.connection.commit()
            
            print(f"成功插入/更新 {cursor.rowcount} 条电影记录")
            
        except Error as e:
            print(f"插入电影数据失败: {e}")
            self.connection.rollback()
    
    def insert_movie_details(self, movie_id, details):
        """插入电影详细信息"""
        try:
            cursor = self.connection.cursor()
            
            insert_query = """
                INSERT INTO movie_details (movie_id, director, actors, runtime, genres, plot)
                VALUES (%s, %s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                    director = VALUES(director),
                    actors = VALUES(actors),
                    runtime = VALUES(runtime),
                    genres = VALUES(genres),
                    plot = VALUES(plot)
            """
            
            cursor.execute(insert_query, (
                movie_id,
                details["director"],
                details["actors"],
                details["runtime"],
                details["genres"],
                details["plot"]
            ))
            
            self.connection.commit()
            print(f"成功插入/更新电影ID {movie_id} 的详细信息")
            
        except Error as e:
            print(f"插入电影详情失败: {e}")
            self.connection.rollback()
    
    def calculate_rating_stats(self):
        """计算评分统计数据"""
        try:
            cursor = self.connection.cursor()
            
            # 计算每年的平均评分和电影数量
            rating_stats_query = """
                INSERT INTO rating_stats (year, avg_rating, total_movies)
                SELECT year, AVG(rating) AS avg_rating, COUNT(*) AS total_movies
                FROM movies
                GROUP BY year
                ON DUPLICATE KEY UPDATE
                    avg_rating = VALUES(avg_rating),
                    total_movies = VALUES(total_movies)
            """
            
            cursor.execute(rating_stats_query)
            self.connection.commit()
            
            print(f"成功更新评分统计数据，影响 {cursor.rowcount} 条记录")
            
        except Error as e:
            print(f"计算评分统计失败: {e}")
    
    def calculate_genre_stats(self):
        """计算类型统计数据"""
        try:
            cursor = self.connection.cursor()
            
            # 计算各类型的电影数量和平均评分
            genre_stats_query = """
                INSERT INTO genre_stats (genre, total_movies, avg_rating)
                SELECT genre, COUNT(*) AS total_movies, AVG(rating) AS avg_rating
                FROM (
                    SELECT movie_id, genre
                    FROM movies
                    JOIN movie_details ON movies.id = movie_details.movie_id
                    CROSS JOIN UNNEST(STRING_TO_ARRAY(genres, ', ')) AS genre
                ) AS genre_data
                JOIN movies ON genre_data.movie_id = movies.id
                GROUP BY genre
                ON DUPLICATE KEY UPDATE
                    total_movies = VALUES(total_movies),
                    avg_rating = VALUES(avg_rating)
            """
            
            cursor.execute(genre_stats_query)
            self.connection.commit()
            
            print(f"成功更新类型统计数据，影响 {cursor.rowcount} 条记录")
            
        except Error as e:
            print(f"计算类型统计失败: {e}")
    
    def get_movies_by_year(self, year):
        """按年份获取电影数据"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT * FROM movies
                WHERE year = %s
                ORDER BY rating DESC
            """
            cursor.execute(query, (year,))
            return pd.DataFrame(cursor.fetchall())
        except Error as e:
            print(f"查询失败: {e}")
            return None
    
    def get_top_movies_by_genre(self, genre, limit=10):
        """按类型获取热门电影"""
        try:
            cursor = self.connection.cursor(dictionary=True)
            query = """
                SELECT movies.*, movie_details.genres
                FROM movies
                JOIN movie_details ON movies.id = movie_details.movie_id
                WHERE FIND_IN_SET(%s, genres) > 0
                ORDER BY rating DESC
                LIMIT %s
            """
            cursor.execute(query, (genre, limit))
            return pd.DataFrame(cursor.fetchall())
        except Error as e:
            print(f"查询失败: {e}")
            return None

7.3 数据分析与报告生成
电影数据分析实现：
# movie_analyzer.py
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

class MovieAnalyzer:
    def __init__(self, mysql_connector):
        self.mysql = mysql_connector
    
    def generate_rating_trend_report(self, start_year=1990, end_year=2024):
        """生成评分趋势报告"""
        # 获取评分统计数据
        rating_stats_df = pd.read_sql(
            "SELECT year, avg_rating, total_movies FROM rating_stats",
            self.mysql.connection
        )
        
        # 过滤指定年份范围
        rating_stats_df = rating_stats_df[(rating_stats_df["year"] >= start_year) & 
                                         (rating_stats_df["year"] <= end_year)]
        
        # 创建图表
        plt.figure(figsize=(12, 6))
        
        # 子图1：评分趋势
        plt.subplot(1, 2, 1)
        plt.plot(rating_stats_df["year"], rating_stats_df["avg_rating"], 
                marker="o", linewidth=2, markersize=8)
        plt.title("IMDb Top 250 Average Rating Trend", fontsize=14, fontweight="bold")
        plt.xlabel("Year")
        plt.ylabel("Average Rating")
        plt.grid(True, alpha=0.3)
        plt.ylim(7.5, 9.5)
        
        # 添加数值标签
        for i, (year, rating) in enumerate(zip(rating_stats_df["year"], rating_stats_df["avg_rating"])):
            plt.annotate(f"{rating:.2f}", (year, rating), textcoords="offset points", xytext=(0,10), ha='center')
        
        # 子图2：每年电影数量
        plt.subplot(1, 2, 2)
        plt.bar(rating_stats_df["year"], rating_stats_df["total_movies"], 
               color="skyblue", alpha=0.7)
        plt.title("Number of Movies per Year", fontsize=14, fontweight="bold")
        plt.xlabel("Year")
        plt.ylabel("Number of Movies")
        plt.grid(True, alpha=0.3, axis="y")
        
        plt.tight_layout()
        plt.savefig("rating_trend_report.png", dpi=300, bbox_inches="tight")
        plt.close()
        
        print("评分趋势报告已生成：rating_trend_report.png")
        
        return rating_stats_df
    
    def generate_genre_analysis_report(self):
        """生成类型分析报告"""
        # 获取类型统计数据
        genre_stats_df = pd.read_sql(
            "SELECT genre, total_movies, avg_rating FROM genre_stats",
            self.mysql.connection
        )
        
        # 过滤至少有10部电影的类型
        genre_stats_df = genre_stats_df[genre_stats_df["total_movies"] >= 10]
        
        # 创建图表
        plt.figure(figsize=(14, 8))
        
        # 子图1：各类型电影数量
        plt.subplot(2, 2, 1)
        plt.pie(genre_stats_df["total_movies"], labels=genre_stats_df["genre"], 
               autopct="%1.1f%%", startangle=90)
        plt.title("Movie Distribution by Genre", fontsize=14, fontweight="bold")
        
        # 子图2：各类型平均评分
        plt.subplot(2, 2, 2)
        bars = plt.barh(genre_stats_df["genre"], genre_stats_df["avg_rating"], 
                       color="coral", alpha=0.7)
        plt.title("Average Rating by Genre", fontsize=14, fontweight="bold")
        plt.xlabel("Average Rating")
        plt.xlim(7.5, 9.5)
        
        # 添加数值标签
        for bar, rating in zip(bars, genre_stats_df["avg_rating"]):
            plt.text(rating + 0.05, bar.get_y() + bar.get_height()/2, 
                    f"{rating:.2f}", va="center")
        
        # 子图3：类型热度vs评分散点图
        plt.subplot(2, 2, 3)
        plt.scatter(genre_stats_df["total_movies"], genre_stats_df["avg_rating"], 
                  s=genre_stats_df["total_movies"]*20, alpha=0.5, color="green")
        plt.title("Genre Popularity vs Rating", fontsize=14, fontweight="bold")
        plt.xlabel("Number of Movies")
        plt.ylabel("Average Rating")
        
        # 子图4：类型分布条形图
        plt.subplot(2, 2, 4)
        plt.bar(genre_stats_df["genre"], genre_stats_df["total_movies"], 
               color="lightgreen", alpha=0.7)
        plt.title("Movies per Genre", fontsize=14, fontweight="bold")
        plt.xticks(rotation=45, ha="right")
        plt.grid(True, alpha=0.3, axis="y")
        
        plt.tight_layout()
        plt.savefig("genre_analysis_report.png", dpi=300, bbox_inches="tight")
        plt.close()
        
        print("类型分析报告已生成：genre_analysis_report.png")
        
        return genre_stats_df
    
    def generate_top_movies_report(self, year=None, genre=None, limit=10):
        """生成热门电影报告"""
        # 构建查询条件
        query = """
            SELECT movies.*, movie_details.director, movie_details.actors, movie_details.genres
            FROM movies
            JOIN movie_details ON movies.id = movie_details.movie_id
        """
        
        conditions = []
        params = []
        
        if year:
            conditions.append("movies.year = %s")
            params.append(year)
        
        if genre:
            conditions.append("FIND_IN_SET(%s, movie_details.genres) > 0")
            params.append(genre)
        
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        
        query += " ORDER BY movies.rating DESC LIMIT %s"
        params.append(limit)
        
        # 执行查询
        top_movies_df = pd.read_sql(query, self.mysql.connection, params=params)
        
        # 创建报告内容
        report_title = "Top Movies Report"
        if year and genre:
            report_title = f"Top {limit} Movies in {year} - {genre} Genre"
        elif year:
            report_title = f"Top {limit} Movies in {year}"
        elif genre:
            report_title = f"Top {limit} {genre} Movies"
        
        # 创建表格
        table_data = []
        for i, row in top_movies_df.iterrows():
            table_data.append({
                "Rank": row["rank"],
                "Title": row["title"],
                "Year": row["year"],
                "Rating": row["rating"],
                "Director": row["director"],
                "Genres": row["genres"]
            })
        
        top_movies_df_formatted = pd.DataFrame(table_data)
        
        # 保存为Excel文件
        output_file = f"top_{limit}_movies"
        if year:
            output_file += f"_{year}"
        if genre:
            output_file += f"_{genre}"
        output_file += ".xlsx"
        
        with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
            top_movies_df_formatted.to_excel(writer, sheet_name="Top Movies", index=False)
            
            # 添加电影详情页
            details_sheet = pd.DataFrame(top_movies_df[["title", "actors", "plot"]])
            details_sheet.to_excel(writer, sheet_name="Movie Details", index=False)
        
        print(f"热门电影报告已生成：{output_file}")
        
        return top_movies_df_formatted

# 示例使用
if __name__ == "__main__":
    # 连接MySQL数据库
    mysql = MySQLConnector(
        host="localhost",
        user="root",
        password="your_password",
        database="movie_analysis"
    )
    
    # 创建分析器
    analyzer = MovieAnalyzer(mysql)
    
    # 生成评分趋势报告（1990-2024）
    analyzer.generate_rating_trend_report()
    
    # 生成类型分析报告
    analyzer.generate_genre_analysis_report()
    
    # 生成2020年代热门电影报告
    analyzer.generate_top_movies_report(year=2020, limit=20)
    
    # 生成科幻类型热门电影报告
    analyzer.generate_top_movies_report(genre="Sci-Fi", limit=15)
    
    # 生成综合热门电影报告
    analyzer.generate_top_movies_report(limit=25)

8. 网站设计与用户界面开发
8.1 整体设计风格与主题
设计风格说明：
本项目采用现代、简洁、科技感的设计风格，整体色调以蓝白色为主，搭配少量橙色作为强调色。设计理念体现 AI 技术的先进性和创新性，同时保持用户界面的易用性和美观性。
色彩方案：
主色调：#2c3e50（深蓝）
次要色调：#3498db（蓝）
强调色：#e74c3c（橙红）
背景色：#ecf0f1（浅灰）
白色：#ffffff
字体方案：
标题字体：Roboto Condensed（无衬线字体）
正文字体：Roboto（无衬线字体）
代码字体：Consolas（等宽字体）
8.2 响应式网页设计
响应式设计实现：
使用 CSS Grid 和 Flexbox 实现完全响应式布局，确保在不同设备上都有良好的显示效果。
/* 基础样式 */
body {
    font-family: 'Roboto', sans-serif;
    line-height: 1.6;
    margin: 0;
    padding: 0;
}

/* 响应式网格布局 */
.container {
    max-width: 1200px;
    margin: 0 auto;
    padding: 20px;
}

/* 导航栏 */
.navbar {
    background-color: #2c3e50;
    color: #fff;
    padding: 15px;
    position: sticky;
    top: 0;
    z-index: 1000;
}

.navbar .nav-links {
    display: flex;
    justify-content: flex-end;
    list-style: none;
    margin: 0;
    padding: 0;
}

.navbar .nav-links li {
    margin-left: 20px;
}

.navbar .nav-links a {
    color: #fff;
    text-decoration: none;
    font-weight: 500;
}

.navbar .nav-links a:hover {
    color: #e74c3c;
}

/* 响应式导航（手机版） */
@media (max-width: 768px) {
    .navbar .nav-links {
        display: none;
    }
    
    .navbar .menu-icon {
        display: block;
        cursor: pointer;
    }
    
    .navbar .nav-links.active {
        display: block;
        position: absolute;
        top: 50px;
        left: 0;
        right: 0;
        background-color: #2c3e50;
        padding: 10px;
    }
}

/* 作品展示网格 */
.work-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 20px;
    margin-top: 20px;
}

.work-item {
    background-color: #fff;
    border-radius: 8px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
    overflow: hidden;
}

.work-item:hover {
    transform: translateY(-5px);
    box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    transition: all 0.3s ease;
}

.work-image {
    width: 100%;
    height: 200px;
    object-fit: cover;
}

.work-content {
    padding: 15px;
}

.work-title {
    font-size: 1.2em;
    margin-bottom: 10px;
}

.work-meta {
    font-size: 0.9em;
    color: #666;
}

/* 作品详情页面 */
.work-detail {
    display: grid;
    grid-template-columns: 1fr 2fr;
    gap: 30px;
    margin-top: 30px;
}

.work-detail .work-preview {
    width: 100%;
    height: 500px;
    background-color: #eee;
}

.work-detail .work-info {
    padding: 20px;
}

/* 移动端适配 */
@media (max-width: 768px) {
    .work-detail {
        grid-template-columns: 1fr;
    }
    
    .work-detail .work-preview {
        height: 300px;
    }
}

/* 卡片式布局 */
.card {
    background-color: #fff;
    border-radius: 8px;
    padding: 20px;
    margin-bottom: 20px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.1);
}

.card-title {
    font-size: 1.5em;
    margin-bottom: 15px;
    border-bottom: 2px solid #e74c3c;
    padding-bottom: 5px;
}

/* 按钮样式 */
.btn {
    display: inline-block;
    padding: 10px 20px;
    border-radius: 4px;
    text-decoration: none;
    font-weight: 500;
    transition: all 0.3s ease;
}

.btn-primary {
    background-color: #3498db;
    color: #fff;
}

.btn-primary:hover {
    background-color: #2980b9;
}

.btn-secondary {
    background-color: #e74c3c;
    color: #fff;
}

.btn-secondary:hover {
    background-color: #c0392b;
}

/* 表格样式 */
table {
    width: 100%;
    border-collapse: collapse;
    margin-top: 20px;
}

th, td {
    padding: 12px;
    text-align: left;
    border-bottom: 1px solid #ddd;
}

th {
    background-color: #f8f9fa;
    font-weight: 500;
}

tr:hover {
    background-color: #f5f5f5;
}

8.3 前端页面布局实现
首页布局实现：
<!-- index.html -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Art Gallery - Home</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <nav class="navbar">
        <div class="container">
            <div class="logo">AI Art Gallery</div>
            <ul class="nav-links">
                <li><a href="#home">Home</a></li>
                <li><a href="#works">Works</a></li>
                <li><a href="#analytics">Analytics</a></li>
                <li><a href="#about">About</a></li>
                <li><a href="#contact">Contact</a></li>
            </ul>
        </div>
    </nav>
    
    <section id="hero" class="hero">
        <div class="container">
            <h1>Welcome to AI Art Gallery</h1>
            <p>Showcase your AI-generated masterpieces and analyze user engagement</p>
            <a href="#upload" class="btn btn-primary">Upload Your Work</a>
        </div>
    </section>
    
    <section id="features" class="features">
        <div class="container">
            <h2 class="section-title">Key Features</h2>
            
            <div class="feature-grid">
                <div class="feature-card">
                    <h3>Multi-type Support</h3>
                    <p>Upload images, videos, and audio files</p>
                </div>
                
                <div class="feature-card">
                    <h3>Real-time Analytics</h3>
                    <p>Track views, likes, and user engagement</p>
                </div>
                
                <div class="feature-card">
                    <h3>Automated Publishing</h3>
                    <p>Auto-publish to social media platforms</p>
                </div>
                
                <div class="feature-card">
                    <h3>User-friendly Interface</h3>
                    <p>Clean, responsive design for all devices</p>
                </div>
            </div>
        </div>
    </section>
    
    <section id="recent-works" class="recent-works">
        <div class="container">
            <h2 class="section-title">Recent Works</h2>
            
            <div class="work-grid" id="recentWorksGrid"></div>
            
            <a href="works.html" class="btn btn-secondary">View All Works</a>
        </div>
    </section>
    
    <section id="analytics-preview" class="analytics-preview">
        <div class="container">
            <h2 class="section-title">Work Analytics Preview</h2>
            
            <div class="card">
                <h3>Total Works: <span id="totalWorks">0</span></h3>
                <h3>Total Views: <span id="totalViews">0</span></h3>
                <h3>Total Likes: <span id="totalLikes">0</span></h3>
            </div>
            
            <div class="card">
                <h3>Top 3 Most Viewed Works</h3>
                <div id="topWorksList"></div>
            </div>
        </div>
    </section>
    
    <footer class="footer">
        <div class="container">
            <p>&copy; 2024 AI Art Gallery. All rights reserved.</p>
            <div class="social-links">
                <a href="#"><img src="icons/twitter.png" alt="Twitter"></a>
                <a href="#"><img src="icons/facebook.png" alt="Facebook"></a>
                <a href="#"><img src="icons/instagram.png" alt="Instagram"></a>
            </div>
        </div>
    </footer>

    <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-app.js"></script>
    <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-firestore.js"></script>
    <script src="app.js"></script>
</body>
</html>

作品列表页面布局实现：
<!-- works.html -->
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>AI Art Gallery - Works</title>
    <link rel="stylesheet" href="styles.css">
</head>
<body>
    <nav class="navbar">
        <div class="container">
            <div class="logo">AI Art Gallery</div>
            <ul class="nav-links">
                <li><a href="/">Home</a></li>
                <li><a href="#works" class="active">Works</a></li>
                <li><a href="/analytics.html">Analytics</a></li>
                <li><a href="/about.html">About</a></li>
                <li><a href="/contact.html">Contact</a></li>
            </ul>
        </div>
    </nav>
    
    <section id="works" class="works-page">
        <div class="container">
            <h2 class="section-title">All Works</h2>
            
            <div class="filter-section">
                <select id="typeFilter">
                    <option value="">All Types</option>
                    <option value="image">Images</option>
                    <option value="video">Videos</option>
                    <option value="audio">Audio</option>
                </select>
                
                <input type="text" id="searchInput" placeholder="Search by title or tags...">
            </div>
            
            <div class="work-grid" id="worksGrid"></div>
            
            <div class="pagination" id="pagination"></div>
        </div>
    </section>

    <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-app.js"></script>
    <script src="https://www.gstatic.com/firebasejs/9.15.0/firebase-firestore.js"></script>
    <script src="works.js"></script>
</body>
</html>

9. 系统集成与部署
9.1 多系统整合方案
系统架构整合图：
+---------------------+
| Firebase (Cloud)    |
|  - Firestore DB     |
|  - Cloud Storage    |
|  - Analytics        |
|  - Cloud Functions  |
+---------------------+
        ^  ^  ^
        |  |  |
        |  |  +- 薪资计算工具 (EXE)
        |  +--- 电影数据爬虫 (Python)
        +----- n8n 工作流引擎
               |
               +- YouTube 自动发布
               +- 社交媒体发布
               +- 每日新闻采集
               +- AI视频生成

系统集成要点：
Firebase 集成：
所有前端页面通过 Firebase SDK 直接访问 Firestore 和 Storage
使用 Firebase Authentication 进行用户认证
通过 Firebase Analytics 收集用户行为数据
n8n 集成：
使用 n8n 的 Webhook 节点接收 Firebase Cloud Functions 的通知
通过 n8n 的 API 节点调用 Firebase 数据库
实现定时任务和自动化流程
Python 工具集成：
薪资计算工具作为独立 EXE 运行，可通过命令行或 GUI 使用
电影数据爬虫定时运行，将数据存储到 MySQL 数据库
通过 Python 脚本调用 Firebase Admin SDK 更新数据
MySQL 集成：
电影数据存储在 MySQL 数据库
通过 Python 脚本实现 MySQL 与 Firebase 数据同步
使用 SQLAlchemy 进行数据库操作
9.2 服务器环境配置
服务器环境要求：
操作系统：Ubuntu 20.04 LTS 或更高版本
Web 服务器：Nginx
数据库：MySQL 8.0+
运行时环境：
Node.js 16+
Python 3.8+
Java Runtime Environment (for n8n)
服务器配置脚本示例：
# 安装必要的系统包
sudo apt update
sudo apt install -y nginx mysql-server python3 python3-pip nodejs npm openjdk-11-jre

# 安装Node.js 16（如果系统版本较老）
curl -sL https://deb.nodesource.com/setup_16.x | sudo -E bash -
sudo apt install -y nodejs

# 安装Firebase CLI
npm install -g firebase-tools

# 安装Python依赖包
pip3 install firebase-admin pandas numpy requests beautifulsoup4 sqlalchemy python-dotenv

# 安装n8n（使用Docker方式）
curl -sL https://raw.githubusercontent.com/n8n-io/n8n/master/scripts/installers/ubuntu.sh | sudo -E bash -

# 配置MySQL
sudo mysql_secure_installation

# 创建MySQL数据库
mysql -u root -p <<EOF
CREATE DATABASE movie_analysis;
CREATE USER 'movie_user'@'localhost' IDENTIFIED BY 'password';
GRANT ALL PRIVILEGES ON movie_analysis.* TO 'movie_user'@'localhost';
FLUSH PRIVILEGES;
EOF

# 配置Nginx虚拟主机
sudo nano /etc/nginx/sites-available/ai-art-gallery

# 添加以下内容
server {
    listen 80;
    server_name ai-art-gallery.com www.ai-art-gallery.com;
    
    root /var/www/ai-art-gallery;
    index index.html;
    
    location / {
        try_files $uri $uri/ /index.html;
    }
    
    location /api/ {
        proxy_pass http://localhost:5000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /functions/ {
        proxy_pass http://localhost:5001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}

# 启用虚拟主机
sudo ln -s /etc/nginx/sites-available/ai-art-gallery /etc/nginx/sites-enabled/
sudo systemctl restart nginx

# 配置Firebase项目
firebase login
firebase init hosting

# 配置Firebase Cloud Functions
cd functions
npm install
npm install -g firebase-functions

# 配置定时任务（Cron）
crontab -e

# 添加以下定时任务
# 每天凌晨3点运行电影数据爬虫
0 3 * * * python3 /var/www/ai-art-gallery/movie_scraper.py

# 每天凌晨2点运行n8n工作流
0 2 * * * n8n start --production

9.3 网站上线部署
部署流程：
代码部署：
# 克隆项目代码
git clone https://github.com/your-username/ai-art-gallery.git
cd ai-art-gallery

# 安装依赖
npm install

# 构建前端代码
npm run build

# 部署到Firebase Hosting
firebase deploy --only hosting

# 部署Cloud Functions
cd functions
npm install
firebase deploy --only functions

数据库初始化：
# 初始化MySQL数据库
python3 init_database.py

# 导入初始数据
python3 import_initial_data.py

n8n 工作流部署：
登录 n8n 界面（http://localhost:5678）
导入预配置的工作流文件
配置各个节点的认证信息（Firebase、YouTube、社交媒体等）
启动工作流
系统测试：
访问网站首页，验证基本功能
测试作品上传功能
验证用户认证功能
测试数据分析功能
验证自动化发布功能
监控配置：
配置系统日志监控
设置错误报警机制
配置性能监控
部署后验证清单：
✅ 网站能够正常访问
✅ 用户能够注册和登录
✅ 能够上传和查看作品
✅ 数据分析页面正常显示
✅ n8n 工作流正常运行
✅ 定时任务正常执行
✅ 数据能够正确存储和同步
✅ 自动化发布功能正常
✅ 错误日志能够正常记录
✅ 系统性能符合要求
10. 扩展功能与优化建议
10.1 功能扩展方向
近期扩展计划（1-3 个月）：
用户个人中心：
作品管理（编辑、删除、下架）
收藏夹功能
关注和粉丝系统
作品统计分析
高级搜索功能：
多维度搜索（类型、标签、年份、评分等）
筛选和排序功能
模糊搜索和自动补全
社交功能增强：
私信系统
作品评论回复功能
作品分享到社交媒体
活动和展览信息发布
API 接口开放：
RESTful API 接口
第三方应用集成
数据导出功能
移动端适配：
原生移动应用开发
PWA（渐进式 Web 应用）支持
移动端专属功能
中期扩展计划（3-6 个月）：
AI 智能推荐系统：
基于用户行为的个性化推荐
协同过滤算法
内容相似度分析
作品版权保护：
数字水印技术
版权登记系统
侵权检测功能
商业化功能：
作品销售功能
会员系统
广告投放平台
高级分析功能：
实时数据监控
预测分析
竞品分析
区块链集成：
NFT 作品支持
智能合约功能
去中心化存储
10.2 性能优化策略
前端性能优化：
资源优化：
使用 Webpack 进行代码打包和压缩
图片懒加载技术
CDN 加速静态资源
字体图标替代图片图标
代码优化：
代码分割和按需加载
使用 React.lazy 进行组件懒加载
虚拟滚动技术（用于长列表）
防抖和节流技术
渲染优化：
使用 React.memo 优化组件重渲染
虚拟 DOM 优化
CSS 动画优化
后端性能优化：
数据库优化：
索引优化（特别是常用查询字段）
数据库连接池配置
查询优化（避免 N+1 查询）
读写分离（使用 Slave 数据库）
缓存策略：
Redis 缓存热门数据
CDN 缓存静态资源
浏览器缓存策略
应用层缓存
负载均衡：
使用 Nginx 进行负载均衡
多服务器部署
自动扩缩容机制
异步处理：
使用消息队列（如 RabbitMQ）处理异步任务
延迟任务处理
批量数据处理
系统监控与优化：
性能监控：
使用 Prometheus 进行性能指标监控
Grafana 进行数据可视化
系统日志分析
安全监控：
入侵检测系统
异常行为监控
数据加密传输
成本优化：
自动休眠机制（非工作时间）
资源使用监控
成本分析报告
用户体验优化：
页面加载速度优化
错误提示优化
操作流程简化
技术栈升级建议：
前端框架升级：
使用 React 18 + 新特性
使用 TypeScript 进行类型检查
引入新的状态管理方案
后端技术升级：
升级 Node.js 版本到最新 LTS
使用新的数据库技术（如 MongoDB）
引入微服务架构
AI 技术集成：
集成更多 AI 服务（如 GPT-4、DALL-E 3）
实现智能内容审核
自动化作品分类和标签
云服务升级：
迁移到 Google Cloud Platform
使用更多 Cloud Native 技术
实现容器化部署
通过以上优化和扩展，AI 作品展示与数据分析网站将能够更好地满足用户需求，提供更优质的使用体验，同时具备良好的可扩展性和性能表现。
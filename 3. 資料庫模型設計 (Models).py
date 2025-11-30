from django.db import models

class Project(models.Model):
    # 定義作品類別選項
    CATEGORY_CHOICES = [
        ('video', '設計影片'),
        ('python', 'Python 編碼'),
        ('web', '商用網站'),
    ]

    title = models.CharField(max_length=200, verbose_name="作品標題")
    description = models.TextField(verbose_name="作品描述")
    category = models.CharField(max_length=10, choices=CATEGORY_CHOICES, verbose_name="分類")
    image = models.ImageField(upload_to='portfolio_images/', verbose_name="作品封面/縮圖")
    
    # 針對不同類別的欄位 (可以設為選填)
    video_url = models.URLField(blank=True, null=True, verbose_name="影片連結 (YouTube/Vimeo)")
    code_snippet = models.TextField(blank=True, null=True, verbose_name="Python 程式碼片段")
    website_link = models.URLField(blank=True, null=True, verbose_name="客戶網站連結")
    
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

exit()
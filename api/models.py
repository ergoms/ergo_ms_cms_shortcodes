from django.conf import settings
from django.db import models


class CmsShortcodeCategory(models.Model):
    name = models.CharField(max_length=100)


class CmsShortcodeTemplate(models.Model):
    name = models.CharField(max_length=100, unique=True)
    component_type = models.ForeignKey(
        'CmsShortcodeCategory',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='templates'
    )
    class_list = models.JSONField(default=list, blank=True)
    extra_data = models.JSONField(default=dict, blank=True)
    is_active = models.BooleanField(default=True)
    icon_name = models.CharField(max_length=100, blank=True, null=True, help_text='Имя иконки из lucide-vue-next')
    allow_children = models.BooleanField(default=False, help_text='Можно ли вкладывать в этот компонент другие компоненты')
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_of_creation = models.DateField(auto_now_add=True)
    last_update = models.DateTimeField(auto_now=True)
    position = models.PositiveIntegerField(default=0)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='children')
    content = models.TextField(blank=True, help_text='Опциональный HTML или текст')

    def __str__(self):
        return f"{self.name} ({self.component_type})"


class CmsPage(models.Model):
    name = models.CharField(max_length=100, unique=True)
    slug = models.SlugField(max_length=100, unique=True, blank=True, null=True)
    creator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    date_of_creation = models.DateTimeField(auto_now_add=True)
    last_update = models.DateTimeField(auto_now=True)
    is_homepage = models.BooleanField(
        default=False,
        verbose_name="Главная страница",
        help_text="Является ли эта страница главной"
    )

    published_data = models.JSONField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    published_homepage = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['published_homepage'],
                condition=models.Q(published_homepage=True),
                name='cms_shortcodes_one_public_homepage',
            ),
        ]

    def get_full_url(self):
        return f'/shortcodes/{self.slug or "home"}'

    full_url = property(get_full_url)

    def __str__(self):
        return self.name


class CmsShortcodeInstance(models.Model):
    page = models.ForeignKey(CmsPage, on_delete=models.CASCADE, related_name='instances', db_index=True)
    parent = models.ForeignKey('self', null=True, blank=True, on_delete=models.CASCADE, related_name='children', db_index=True)
    template = models.ForeignKey(CmsShortcodeTemplate, on_delete=models.PROTECT, help_text='Шаблон компонента')
    class_list = models.JSONField(default=list, blank=True)
    extra_data = models.JSONField(default=dict, blank=True)
    position = models.PositiveIntegerField(default=0)
    date_of_creation = models.DateTimeField(auto_now_add=True)
    last_update = models.DateTimeField(auto_now=True)
    uid = models.CharField(max_length=64, unique=True, db_index=True)
    is_active = models.BooleanField(default=True)
    icon_name = models.CharField(max_length=100, blank=True, null=True)
    allow_children = models.BooleanField(default=False)

    class Meta:
        ordering = ['position']
        constraints = [
            models.UniqueConstraint(fields=['parent', 'position'], name='unique_position_per_parent')
        ]

    def __str__(self):
        return f"{self.template.name} on {self.page.slug if self.page else 'внутри другого блока'}"


class SiteLayout(models.Model):
    applied_blocks = models.JSONField(default=list, blank=True)
    header_template = models.ForeignKey(
        CmsShortcodeTemplate,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    footer_template = models.ForeignKey(
        CmsShortcodeTemplate,
        null=True, blank=True,
        on_delete=models.SET_NULL,
        related_name='+'
    )
    menu_pages = models.ManyToManyField(
        CmsPage,
        blank=True,
        related_name='+'
    )

    def save(self, *args, **kwargs):
        self.pk = 1
        super().save(*args, **kwargs)

    def __str__(self):
        return 'Site-wide layout (singleton)'

    class Meta:
        verbose_name = 'Глобальный Layout'
        verbose_name_plural = 'Глобальный Layout'

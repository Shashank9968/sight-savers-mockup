<?php
defined( 'ABSPATH' ) || exit;
/**
 * Not found. Bilingual, links to both home pages.
 */
get_header();
?>
<main id="main" class="wrap" style="padding:96px 0 120px;text-align:center">
	<span class="mono">404</span>
	<h1 class="d2" style="margin:18px 0 8px">Page not found</h1>
	<p class="lead" lang="ar" dir="rtl">الصفحة غير موجودة</p>
	<div class="ctas" style="margin-top:28px;justify-content:center">
		<a class="btn btn-ink" href="<?php echo esc_url( sso_url( 'index', 'en' ) ); ?>">Home</a>
		<a class="btn btn-line" href="<?php echo esc_url( sso_url( 'index', 'ar' ) ); ?>" lang="ar">الرئيسية</a>
	</div>
</main>
<?php
get_footer();

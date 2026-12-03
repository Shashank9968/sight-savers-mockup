<?php
defined( 'ABSPATH' ) || exit;
/**
 * Fallback for anything that is not a Sight Savers page (posts, archives, pages without a template).
 */
get_header();
?>
<main id="main" class="wrap" style="padding:64px 0 96px">
<?php
if ( have_posts() ) {
	while ( have_posts() ) {
		the_post();
		?>
		<article <?php post_class(); ?>>
			<h1 class="d2"><?php the_title(); ?></h1>
			<div class="lead"><?php the_content(); ?></div>
		</article>
		<?php
	}
	the_posts_navigation();
} else {
	echo '<p class="lead">' . esc_html__( 'Nothing found.', 'sight-savers-optics' ) . '</p>';
}
?>
<p style="margin-top:28px"><a class="btn btn-ink" href="<?php echo esc_url( home_url( '/' ) ); ?>">Sight Savers Optics</a></p>
</main>
<?php
get_footer();

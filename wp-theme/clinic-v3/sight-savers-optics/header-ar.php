<?php
defined( 'ABSPATH' ) || exit;
/**
 * Document head and <body> open for AR pages. The site's own header markup is part of each page fragment.
 */
$sso = sso_page();
?><!doctype html>
<html <?php language_attributes(); ?> data-theme="p2" data-root="<?php echo esc_attr( trailingslashit( get_template_directory_uri() ) ); ?>">
<head><meta charset="<?php bloginfo( 'charset' ); ?>"><meta name="google" content="notranslate"><meta name="viewport" content="width=device-width,initial-scale=1">
<?php wp_head(); ?>
</head>
<body <?php body_class( $sso ? $sso['body_class'] : '' ); ?>>
<?php wp_body_open(); ?>

"""
Generate High-Quality 3-Page Portrait PDF Report
Professional LinkedIn-ready report with high-resolution charts
"""

import pandas as pd
import matplotlib.pyplot as plt
import matplotlib
import numpy as np
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, 
    Image, Frame, PageTemplate, BaseDocTemplate, KeepTogether
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import os

# Set matplotlib to use a backend that supports high DPI
matplotlib.use('Agg')

# ============================================================================
# Configuration
# ============================================================================

INPUT_FILE = "data/comments_analyzed.csv"
OUTPUT_DIR = "outputs"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "Review_Analysis_Report_final.pdf")
FIG_DIR = os.path.join(OUTPUT_DIR, "figures")

# Page settings (1 pt = 1/72 inch)
PAGE_SIZE = A4
MARGIN = 18 / 72.0 * inch
PAGE_WIDTH = PAGE_SIZE[0] - 2 * MARGIN
PAGE_HEIGHT = PAGE_SIZE[1] - 2 * MARGIN

# Colors
LINKEDIN_BLUE = HexColor('#0077b5')
LINKEDIN_BLUE_LIGHT = HexColor('#e6f3f8')
LINKEDIN_GRAY = HexColor('#f3f2ef')
LINKEDIN_TEXT = HexColor('#000000')
LINKEDIN_TEXT_LIGHT = HexColor('#666666')

# Chart DPI
CHART_DPI = 300

# ============================================================================
# Load Data
# ============================================================================

def load_data():
    """Load analyzed reviews data"""
    try:
        df = pd.read_csv(INPUT_FILE)
        return df
    except FileNotFoundError:
        raise FileNotFoundError(f"Input file not found: {INPUT_FILE}")
    except Exception as e:
        raise Exception(f"Error loading data: {e}")

def summary_stats(df):
    """Calculate summary statistics"""
    total = len(df)
    positive = (df['sentiment'] == 'positive').sum()
    negative = (df['sentiment'] == 'negative').sum()
    neutral = (df['sentiment'] == 'neutral').sum()
    
    positive_pct = (positive / total) * 100
    negative_pct = (negative / total) * 100
    neutral_pct = (neutral / total) * 100
    
    return {
        'total': total,
        'positive': positive,
        'negative': negative,
        'neutral': neutral,
        'positive_pct': positive_pct,
        'negative_pct': negative_pct,
        'neutral_pct': neutral_pct
    }

# ============================================================================
# Generate High-Quality Charts
# ============================================================================

def make_fig_sentiment(df, output_path):
    """Create sentiment distribution pie chart"""
    sentiment_counts = df['sentiment'].value_counts()
    colors_map = {'positive': '#0077b5', 'negative': '#d93025', 'neutral': '#666666'}
    chart_colors = [colors_map.get(s, '#95a5a6') for s in sentiment_counts.index]
    
    fig, ax = plt.subplots(figsize=(4, 4), dpi=CHART_DPI)
    wedges, texts, autotexts = ax.pie(
        sentiment_counts.values,
        labels=[s.capitalize() for s in sentiment_counts.index],
        autopct='%1.1f%%',
        colors=chart_colors,
        startangle=90,
        textprops={'fontsize': 10, 'fontweight': 'bold', 'fontfamily': 'DejaVu Sans'}
    )
    
    ax.set_title('Sentiment Distribution', fontsize=12, fontweight='bold', 
                pad=15, fontfamily='DejaVu Sans')
    
    # Move legend below chart with proper spacing
    ax.legend(wedges, [s.capitalize() for s in sentiment_counts.index], 
             loc='lower center', bbox_to_anchor=(0.5, -0.22),
             ncol=3, frameon=False, fontsize=8, prop={'family': 'DejaVu Sans'})
    
    plt.tight_layout(pad=0.4)
    fig.subplots_adjust(bottom=0.22)
    plt.savefig(output_path, dpi=CHART_DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

def make_fig_theme(df, output_path):
    """Create theme distribution pie chart"""
    theme_counts = df['theme'].value_counts()
    theme_colors_map = {
        'Product': '#1f77b4',
        'Service': '#ff7f0e',
        'Delivery': '#2ca02c',
        'Price': '#d62728',
        'Overall': '#9467bd'
    }
    chart_colors = [theme_colors_map.get(t, '#95a5a6') for t in theme_counts.index]
    labels = theme_counts.index.tolist()
    values = theme_counts.values
    
    fig, ax = plt.subplots(figsize=(4, 4), dpi=CHART_DPI)
    
    # Create explode array to gently separate Service and Price
    explode = [0.05 if label in ['Service', 'Price'] else 0 for label in labels]
    
    wedges, texts, autotexts = ax.pie(
        values,
        labels=labels,
        colors=chart_colors,
        autopct='%1.1f%%',
        startangle=90,
        wedgeprops={'width': 0.5, 'edgecolor': 'white', 'linewidth': 1.5},
        pctdistance=0.8,
        labeldistance=1.05,  # move labels slightly outward
        explode=explode,  # gently separate Service and Price
        textprops={'fontsize': 10, 'fontweight': 'bold', 'fontfamily': 'DejaVu Sans'}
    )
    
    ax.set_title('Theme Distribution', fontsize=12, fontweight='bold', 
                pad=15, fontfamily='DejaVu Sans')
    
    # Move legend below chart with proper spacing
    ax.legend(wedges, labels, loc='lower center', bbox_to_anchor=(0.5, -0.22),
             ncol=3, frameon=False, fontsize=8, prop={'family': 'DejaVu Sans'})
    
    plt.tight_layout(pad=0.4)
    fig.subplots_adjust(bottom=0.22)
    plt.savefig(output_path, dpi=CHART_DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

def make_fig_by_lang(df, output_path, chart_type='sentiment'):
    """Create sentiment or theme by language bar chart"""
    if chart_type == 'sentiment':
        data = pd.crosstab(df['lang'], df['sentiment'])
        title = 'Sentiment by Language'
        colors_map = {'positive': '#0077b5', 'negative': '#d93025', 'neutral': '#666666'}
        chart_colors = [colors_map.get(s, '#95a5a6') for s in data.columns]
    else:
        data = pd.crosstab(df['lang'], df['theme'])
        title = 'Theme by Language'
        theme_colors_map = {
            'Product': '#1f77b4',
            'Service': '#ff7f0e',
            'Delivery': '#2ca02c',
            'Price': '#d62728',
            'Overall': '#9467bd'
        }
        chart_colors = [theme_colors_map.get(t, '#95a5a6') for t in data.columns]
    
    fig, ax = plt.subplots(figsize=(5, 3.5), dpi=CHART_DPI)
    x = np.arange(len(data.index))
    width = 0.2 if chart_type == 'sentiment' else 0.12
    
    for i, col in enumerate(data.columns):
        offset = (i - len(data.columns)/2 + 0.5) * width
        # Map color by theme name (for theme charts) or by index (for sentiment charts)
        if chart_type == 'theme':
            bar_color = theme_colors_map.get(col, '#95a5a6')
        else:
            bar_color = chart_colors[i]
        bars = ax.bar(x + offset, data[col], width,
                     label=col, color=bar_color)
        # Add value labels
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}', ha='center', va='bottom', fontsize=8, fontfamily='DejaVu Sans')
    
    ax.set_xlabel('Language', fontsize=10, fontweight='bold', fontfamily='DejaVu Sans')
    ax.set_ylabel('Count', fontsize=10, fontweight='bold', fontfamily='DejaVu Sans')
    ax.set_title(title, fontsize=11, fontweight='bold', pad=10, fontfamily='DejaVu Sans')
    ax.set_xticks(x)
    ax.set_xticklabels([lang.upper() for lang in data.index], fontsize=9, fontfamily='DejaVu Sans')
    
    # Move legend below chart with proper spacing (for language charts)
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, -0.20), ncol=3, 
             frameon=False, fontsize=8, prop={'family': 'DejaVu Sans'})
    
    ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
    ax.tick_params(labelsize=8)
    
    plt.tight_layout(pad=0.4)
    fig.subplots_adjust(bottom=0.25)  # Increase bottom space to avoid overlap with x-axis
    plt.savefig(output_path, dpi=CHART_DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

def make_fig_heatmap(df, output_path):
    """Create sentiment-theme heatmap"""
    sentiment_theme = pd.crosstab(df['sentiment'], df['theme'])
    
    # Reduce figure size by ~15-20% (from 6x3.5 to 5.0x3.2)
    fig, ax = plt.subplots(figsize=(5.0, 3.2), dpi=CHART_DPI)
    im = ax.imshow(sentiment_theme.values, cmap='Blues', aspect='auto')
    
    ax.set_xticks(np.arange(len(sentiment_theme.columns)))
    ax.set_yticks(np.arange(len(sentiment_theme.index)))
    ax.set_xticklabels(sentiment_theme.columns, fontsize=9, fontfamily='DejaVu Sans')
    ax.set_yticklabels([s.capitalize() for s in sentiment_theme.index], fontsize=9, fontfamily='DejaVu Sans')
    
    # Add text annotations
    for i in range(len(sentiment_theme.index)):
        for j in range(len(sentiment_theme.columns)):
            text = ax.text(j, i, sentiment_theme.iloc[i, j],
                          ha="center", va="center", color="white", 
                          fontweight='bold', fontsize=9, fontfamily='DejaVu Sans')
    
    ax.set_title('Sentiment × Theme Cross-Analysis', fontsize=11, fontweight='bold', 
                pad=10, fontfamily='DejaVu Sans')
    ax.set_xlabel('Theme', fontsize=10, fontweight='bold', fontfamily='DejaVu Sans')
    ax.set_ylabel('Sentiment', fontsize=10, fontweight='bold', fontfamily='DejaVu Sans')
    
    # Add colorbar with reduced width
    cbar = plt.colorbar(im, ax=ax, fraction=0.04, pad=0.03)
    cbar.set_label('Number of Reviews', fontsize=9, fontfamily='DejaVu Sans')
    cbar.ax.tick_params(labelsize=8)
    cbar.ax.set_aspect(25)
    
    plt.tight_layout(pad=1.5)
    plt.subplots_adjust(top=0.9, bottom=0.15, left=0.1, right=0.95)
    plt.savefig(output_path, dpi=CHART_DPI, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

# ============================================================================
# PDF Generation
# ============================================================================

def add_image(path, max_width, keep_ratio=True):
    """Add image to PDF with proper scaling"""
    img = Image(path)
    if keep_ratio:
        # Calculate height to maintain aspect ratio
        aspect_ratio = img.imageWidth / img.imageHeight
        # max_width is already in points, convert to inches for calculation
        img_width_pts = min(max_width, img.imageWidth)
        aspect_ratio = img.imageWidth / img.imageHeight
        img_height_pts = img_width_pts / aspect_ratio
        img = Image(path, width=img_width_pts, height=img_height_pts)
    else:
        img = Image(path, width=max_width)
    return img

def draw_metrics_table(stats, col_width, font_name, font_name_bold):
    """Create compact metrics table"""
    data = [
        ['Total Reviews', f"{stats['total']:,}"],
        ['Positive', f"{stats['positive_pct']:.1f}% ({stats['positive']:,})"],
        ['Negative', f"{stats['negative_pct']:.1f}% ({stats['negative']:,})"],
        ['Neutral', f"{stats['neutral_pct']:.1f}% ({stats['neutral']:,})"]
    ]
    
    table = Table(data, colWidths=[col_width * 0.5, col_width * 0.5])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), LINKEDIN_BLUE),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), font_name_bold),
        ('FONTSIZE', (0, 0), (-1, -1), 9),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 6),
        ('RIGHTPADDING', (0, 0), (-1, -1), 6),
        ('TOPPADDING', (0, 0), (-1, -1), 4),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (1, 0), (1, -1), LINKEDIN_BLUE_LIGHT),
        ('FONTNAME', (1, 0), (1, -1), font_name),
    ]))
    return table

def insight_box(text, width, font_name):
    """Create insight box with light blue background"""
    return Paragraph(
        f"<b>Insight:</b> {text}",
        ParagraphStyle(
            'InsightBox',
            parent=getSampleStyleSheet()['Normal'],
            fontSize=9,
            textColor=LINKEDIN_TEXT,
            spaceAfter=6,
            leftIndent=8,
            backColor=LINKEDIN_BLUE_LIGHT,
            borderPadding=8,
            fontName=font_name
        )
    )

def sample_reviews_block(df, num_samples=6, font_name='Helvetica'):
    """Create sample reviews block"""
    samples = []
    sample_indices = set()
    
    for sentiment in ['positive', 'negative', 'neutral']:
        sample_df = df[df['sentiment'] == sentiment]
        if len(sample_df) > 0:
            sample = sample_df.sample(1).iloc[0]
            samples.append(sample)
            sample_indices.add(sample.name)
    
    # Get more samples if needed
    while len(samples) < num_samples:
        sample = df.sample(1).iloc[0]
        if sample.name not in sample_indices:
            samples.append(sample)
            sample_indices.add(sample.name)
    
    reviews_text = []
    for sample in samples[:num_samples]:
        review_text = sample['text'][:140] + "..." if len(sample['text']) > 140 else sample['text']
        sample_text = (
            f"<b>[lang: {sample['lang'].upper()}] [sentiment: {sample['sentiment']}] "
            f"[theme: {sample['theme']}]</b><br/>"
            f"Review: {review_text}"
        )
        reviews_text.append(Paragraph(sample_text, ParagraphStyle(
            'SampleReview',
            parent=getSampleStyleSheet()['Normal'],
            fontSize=9,
            textColor=LINKEDIN_TEXT,
            spaceAfter=8,
            leading=12,
            fontName=font_name
        )))
    
    return reviews_text

def create_pdf_report(df):
    """Create the 3-page portrait PDF report"""
    
    # Create output directories
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(FIG_DIR, exist_ok=True)
    
    # Calculate statistics
    stats = summary_stats(df)
    
    # Generate all charts
    print("Generating high-quality charts (300 DPI)...")
    sentiment_pie = make_fig_sentiment(df, os.path.join(FIG_DIR, "sentiment.png"))
    theme_pie = make_fig_theme(df, os.path.join(FIG_DIR, "theme.png"))
    sentiment_lang = make_fig_by_lang(df, os.path.join(FIG_DIR, "sentiment_lang.png"), 'sentiment')
    theme_lang = make_fig_by_lang(df, os.path.join(FIG_DIR, "theme_lang.png"), 'theme')
    heatmap = make_fig_heatmap(df, os.path.join(FIG_DIR, "heatmap.png"))
    
    # Create PDF document
    doc = SimpleDocTemplate(
        OUTPUT_FILE,
        pagesize=PAGE_SIZE,
        rightMargin=MARGIN,
        leftMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN
    )
    
    # Register DejaVu Sans font (fallback to built-in Helvetica if not available)
    font_name = 'Helvetica'  # Default to built-in font
    font_name_bold = 'Helvetica-Bold'
    
    try:
        # Try to register DejaVu Sans
        dejavu_paths = [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
            '/usr/share/fonts/TTF/DejaVuSans.ttf',
            'C:/Windows/Fonts/DejaVuSans.ttf',
        ]
        font_registered = False
        for path in dejavu_paths:
            if os.path.exists(path):
                pdfmetrics.registerFont(TTFont('DejaVuSans', path))
                bold_path = path.replace('DejaVuSans.ttf', 'DejaVuSans-Bold.ttf')
                if os.path.exists(bold_path):
                    pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', bold_path))
                else:
                    pdfmetrics.registerFont(TTFont('DejaVuSans-Bold', path))  # Use regular as fallback
                font_name = 'DejaVuSans'
                font_name_bold = 'DejaVuSans-Bold'
                font_registered = True
                print("[OK] DejaVu Sans font registered")
                break
        if not font_registered:
            print("[WARNING] DejaVu Sans not found, using built-in Helvetica")
    except Exception as e:
        print(f"[WARNING] Font registration issue: {e}, using built-in Helvetica")
    
    # Container for content
    story = []
    
    # Define styles (use font_name variables)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=14,
        textColor=LINKEDIN_BLUE,
        spaceAfter=6,
        alignment=TA_LEFT,
        fontName=font_name_bold,
        leading=16
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=9,
        textColor=LINKEDIN_TEXT_LIGHT,
        spaceAfter=10,
        alignment=TA_LEFT,
        fontName=font_name,
        leading=11
    )
    
    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2'],
        fontSize=11,
        textColor=LINKEDIN_TEXT,
        spaceAfter=6,
        spaceBefore=10,
        fontName=font_name_bold,
        leading=13
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=10,
        textColor=LINKEDIN_TEXT,
        spaceAfter=6,
        leading=12,
        fontName=font_name
    )
    
    compact_body = ParagraphStyle(
        'CompactBody',
        parent=styles['Normal'],
        fontSize=9,
        textColor=LINKEDIN_TEXT,
        spaceAfter=4,
        leading=11,
        fontName=font_name
    )
    
    # ========================================================================
    # PAGE 1 - Overview
    # ========================================================================
    
    story.append(Paragraph(
        "Review Sentiment & Theme Analysis (3,000 bilingual reviews – GPT-4o-mini)",
        title_style
    ))
    story.append(Paragraph(
        "Dataset: Amazon bilingual reviews (FR+EN) · Model: GPT-4o-mini · ~450k tokens ($0.13)",
        subtitle_style
    ))
    story.append(Spacer(1, 10))
    
    # Metrics table
    metrics_table = draw_metrics_table(stats, PAGE_WIDTH, font_name, font_name_bold)
    story.append(metrics_table)
    story.append(Spacer(1, 10))
    
    # Two side-by-side charts
    img1 = add_image(sentiment_pie, PAGE_WIDTH * 0.48)
    img2 = add_image(theme_pie, PAGE_WIDTH * 0.48)
    
    chart_table = Table([[img1, img2]], colWidths=[PAGE_WIDTH * 0.48, PAGE_WIDTH * 0.48])
    chart_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (0, -1), PAGE_WIDTH * 0.04),
        ('RIGHTPADDING', (1, 0), (1, -1), 0),
    ]))
    story.append(chart_table)
    story.append(Spacer(1, 10))
    
    # Insight box
    insight = insight_box(
        f"Most comments are negative ({stats['negative_pct']:.1f}%), mainly about product issues.",
        PAGE_WIDTH,
        font_name
    )
    story.append(insight)
    story.append(Spacer(1, 8))
    
    # Separator line
    separator = Table([['']], colWidths=[PAGE_WIDTH])
    separator.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (0, 0), 0.5, LINKEDIN_TEXT_LIGHT),
    ]))
    story.append(separator)
    story.append(Spacer(1, 8))
    
    # ========================================================================
    # PAGE 1 - Language Comparison Section (at bottom of Page 1)
    # ========================================================================
    
    story.append(Paragraph("Language Comparison", heading_style))
    story.append(Spacer(1, 6))
    
    # Two charts side-by-side in a 2-column table
    img3 = add_image(sentiment_lang, PAGE_WIDTH * 0.48)
    img4 = add_image(theme_lang, PAGE_WIDTH * 0.48)
    
    lang_chart_table = Table([[img3, img4]], colWidths=[PAGE_WIDTH * 0.48, PAGE_WIDTH * 0.48])
    lang_chart_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (0, -1), PAGE_WIDTH * 0.04),
        ('RIGHTPADDING', (1, 0), (1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(lang_chart_table)
    
    story.append(PageBreak())
    
    # ========================================================================
    # PAGE 2 - Sentiment × Theme Analysis + Key Insights & Sample Reviews
    # ========================================================================
    
    story.append(Paragraph("Sentiment × Theme Analysis", heading_style))
    story.append(Spacer(1, 6))
    
    # Wrap heatmap + caption in KeepTogether block
    heatmap_content = []
    
    # Heatmap
    img5 = add_image(heatmap, PAGE_WIDTH)
    heatmap_content.append(img5)
    heatmap_content.append(Spacer(1, 6))
    
    # Caption box
    fr_product = len(df[(df['lang'] == 'fr') & (df['theme'] == 'Product')])
    fr_total = len(df[df['lang'] == 'fr'])
    fr_product_pct = (fr_product / fr_total) * 100
    
    caption_text = (
        f"French reviews are more negative (≈{fr_product_pct:.0f}% product-related). "
        f"English reviews focus more on delivery & service."
    )
    heatmap_content.append(Paragraph(
        caption_text,
        ParagraphStyle(
            'Caption',
            parent=styles['Normal'],
            fontSize=8.5,
            textColor=LINKEDIN_TEXT,
            spaceAfter=6,
            leftIndent=8,
            backColor=LINKEDIN_BLUE_LIGHT,
            borderPadding=8,
            fontName=font_name
        )
    ))
    
    # Use KeepTogether to ensure heatmap and caption stay together
    story.append(KeepTogether(heatmap_content))
    story.append(Spacer(1, 8))
    
    # Separator line
    separator2 = Table([['']], colWidths=[PAGE_WIDTH])
    separator2.setStyle(TableStyle([
        ('LINEBELOW', (0, 0), (0, 0), 0.5, LINKEDIN_TEXT_LIGHT),
    ]))
    story.append(separator2)
    story.append(Spacer(1, 6))
    
    # ========================================================================
    # PAGE 2 - Key Insights & Sample Reviews (continued on same page)
    # ========================================================================
    
    story.append(Paragraph("Key Insights & Sample Comments", heading_style))
    story.append(Spacer(1, 6))
    
    # Key Insights
    story.append(Paragraph("Key Insights", ParagraphStyle(
        'SubHeading',
        parent=styles['Heading3'],
        fontSize=10,
        textColor=LINKEDIN_TEXT,
        spaceAfter=6,
        fontName=font_name_bold,
        leading=12
    )))
    
    most_common_sentiment = df['sentiment'].value_counts().index[0]
    most_common_sentiment_pct = (df['sentiment'] == most_common_sentiment).sum() / len(df) * 100
    most_common_theme = df['theme'].value_counts().index[0]
    most_common_theme_pct = (df['theme'] == most_common_theme).sum() / len(df) * 100
    lang_counts = df['lang'].value_counts()
    most_common_lang = lang_counts.index[0]
    most_common_lang_count = lang_counts[most_common_lang]
    
    # Count balanced themes
    delivery_negative = len(df[(df['theme'] == 'Delivery') & (df['sentiment'] == 'negative')])
    delivery_positive = len(df[(df['theme'] == 'Delivery') & (df['sentiment'] == 'positive')])
    price_negative = len(df[(df['theme'] == 'Price') & (df['sentiment'] == 'negative')])
    price_positive = len(df[(df['theme'] == 'Price') & (df['sentiment'] == 'positive')])
    
    insights = [
        f"• Most common sentiment: {most_common_sentiment.capitalize()} ({most_common_sentiment_pct:.1f}%)",
        f"• Most discussed theme: {most_common_theme} ({most_common_theme_pct:.1f}%)",
        f"• Most reviews: {most_common_lang.upper()} (≈{most_common_lang_count:,})",
        f"• Balanced sentiment: Delivery & Price",
        f"• Dataset analyzed with GPT-4o-mini sentiment classifier"
    ]
    
    for insight in insights:
        story.append(Paragraph(insight, compact_body))
    
    story.append(Spacer(1, 6))
    
    # Sample Reviews
    story.append(Paragraph("Sample Reviews", ParagraphStyle(
        'SubHeading',
        parent=styles['Heading3'],
        fontSize=10,
        textColor=LINKEDIN_TEXT,
        spaceAfter=6,
        fontName=font_name_bold,
        leading=12
    )))
    
    reviews = sample_reviews_block(df, 6, font_name)
    for review in reviews:
        story.append(review)
    
    # Add flexible spacer to push footer to bottom of page 2
    story.append(Spacer(1, 0.4*inch))
    
    # Build PDF first
    print(f"Generating PDF: {OUTPUT_FILE}")
    doc.build(story)
    print(f"[OK] PDF report generated successfully: {OUTPUT_FILE}")
    
    # Add footer at bottom center of page 2 using PyPDF2 overlay
    try:
        from PyPDF2 import PdfReader, PdfWriter
        from reportlab.pdfgen import canvas
        from reportlab.lib.pagesizes import A4
        import io
        
        # Read the generated PDF
        reader = PdfReader(OUTPUT_FILE)
        writer = PdfWriter()
        
        # Create footer overlay for page 2 (index 1)
        for i, page in enumerate(reader.pages):
            if i == 1:  # Page 2 (0-indexed, so page 2 is index 1)
                # Create a canvas overlay for the footer
                packet = io.BytesIO()
                c = canvas.Canvas(packet, pagesize=A4)
                c.setFont("Helvetica", 8)
                c.setFillColorRGB(0.4, 0.4, 0.4)  # Grey color (#666666)
                # Center at bottom: A4 width is 595.27 points, height is 841.89 points
                # Position footer lower (y=15) to avoid overlap with last review text
                footer_text = "Generated using OpenAI GPT-4o-mini (with Python) | Visualization by Tao Wang"
                c.drawCentredString(595.27/2, 15, footer_text)
                c.save()
                
                # Merge overlay with page
                packet.seek(0)
                overlay = PdfReader(packet)
                page.merge_page(overlay.pages[0])
            
            writer.add_page(page)
        
        # Write the updated PDF
        with open(OUTPUT_FILE, "wb") as f:
            writer.write(f)
        print(f"[OK] Footer added to page 2")
    except ImportError:
        print("[WARNING] PyPDF2 not available, using built-in footer placement")
        # Fallback: use the existing footer in story
        footer_text = "Generated using OpenAI GPT-4o-mini (with Python) | Visualization by Tao Wang"
        story.append(Paragraph(
            footer_text,
            ParagraphStyle(
                'Footer',
                parent=styles['Normal'],
                fontSize=8,
                textColor=HexColor('#666666'),
                alignment=TA_CENTER,
                fontName=font_name,
                spaceBefore=10,
                spaceAfter=0
            )
        ))
        doc.build(story)

# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Main execution function"""
    print("=" * 70)
    print("High-Quality 3-Page Portrait PDF Report Generator")
    print("=" * 70)
    
    # Load data
    print(f"\n[1] Loading data from {INPUT_FILE}...")
    try:
        df = load_data()
        print(f"[OK] Loaded {len(df)} reviews")
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return
    
    # Generate PDF
    print(f"\n[2] Generating PDF report...")
    try:
        create_pdf_report(df)
        print(f"\n[OK] Report generation complete!")
        print(f"[OK] Output file: {OUTPUT_FILE}")
    except Exception as e:
        print(f"[ERROR] Error generating PDF: {e}")
        import traceback
        traceback.print_exc()
        return

if __name__ == "__main__":
    main()


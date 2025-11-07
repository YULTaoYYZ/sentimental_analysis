"""
Generate Dense LinkedIn PDF Report from Review Analysis
Creates a compact 2-page landscape report with two-column layout
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from reportlab.lib.pagesizes import A4, letter, landscape
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle, 
    Image, KeepTogether, Frame, PageTemplate, BaseDocTemplate, Flowable
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
from reportlab.lib.colors import HexColor
import os
from io import BytesIO

# ============================================================================
# Configuration
# ============================================================================

INPUT_FILE = "data/comments_analyzed.csv"
OUTPUT_DIR = "outputs"
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "Review_Analysis_Report.pdf")

# Try A4 landscape, fallback to Letter landscape
try:
    PAGE_SIZE = landscape(A4)
except:
    PAGE_SIZE = landscape(letter)

# Compact margins: 12pt all around (1pt = 1/72 inch)
MARGIN = 12 / 72.0 * inch
COLUMN_GUTTER = 10 / 72.0 * inch

# Calculate column dimensions
PAGE_WIDTH = PAGE_SIZE[0]
PAGE_HEIGHT = PAGE_SIZE[1]
COLUMN_WIDTH = (PAGE_WIDTH - 2 * MARGIN - COLUMN_GUTTER) / 2
COLUMN_HEIGHT = PAGE_HEIGHT - 2 * MARGIN

# LinkedIn colors
LINKEDIN_BLUE = HexColor('#0077b5')
LINKEDIN_BLUE_LIGHT = HexColor('#e6f3f8')
LINKEDIN_GRAY = HexColor('#f3f2ef')
LINKEDIN_TEXT = HexColor('#000000')
LINKEDIN_TEXT_LIGHT = HexColor('#666666')
LINKEDIN_BG = HexColor('#f5f7fa')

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

# ============================================================================
# Generate Compact Charts
# ============================================================================

def create_sentiment_pie_chart(df, output_path):
    """Create compact sentiment pie chart"""
    sentiment_counts = df['sentiment'].value_counts()
    colors_map = {'positive': '#0077b5', 'negative': '#d93025', 'neutral': '#666666'}
    chart_colors = [colors_map.get(s, '#95a5a6') for s in sentiment_counts.index]
    
    fig, ax = plt.subplots(figsize=(3, 3))
    wedges, texts, autotexts = ax.pie(
        sentiment_counts.values,
        labels=sentiment_counts.index,
        autopct='%1.1f%%',
        colors=chart_colors,
        startangle=90,
        textprops={'fontsize': 9, 'fontweight': 'bold'}
    )
    ax.set_title('Sentiment', fontsize=10, fontweight='bold', pad=8)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

def create_theme_pie_chart(df, output_path):
    """Create compact theme pie chart"""
    theme_counts = df['theme'].value_counts()
    theme_colors_map = {
        'Product': '#0077b5', 'Price': '#00a0dc', 'Delivery': '#005885',
        'Service': '#0073b1', 'Overall': '#666666'
    }
    chart_colors = [theme_colors_map.get(t, '#95a5a6') for t in theme_counts.index]
    
    fig, ax = plt.subplots(figsize=(3, 3))
    wedges, texts, autotexts = ax.pie(
        theme_counts.values,
        labels=theme_counts.index,
        autopct='%1.1f%%',
        colors=chart_colors,
        startangle=90,
        textprops={'fontsize': 9, 'fontweight': 'bold'}
    )
    ax.set_title('Theme', fontsize=10, fontweight='bold', pad=8)
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

def create_sentiment_by_lang_chart(df, output_path):
    """Create compact sentiment by language bar chart"""
    sentiment_by_lang = pd.crosstab(df['lang'], df['sentiment'])
    
    fig, ax = plt.subplots(figsize=(3.5, 2.5))
    x = np.arange(len(sentiment_by_lang.index))
    width = 0.25
    colors_map = {'positive': '#0077b5', 'negative': '#d93025', 'neutral': '#666666'}
    
    for i, sentiment in enumerate(sentiment_by_lang.columns):
        offset = (i - 1) * width
        bars = ax.bar(x + offset, sentiment_by_lang[sentiment], width,
                     label=sentiment.capitalize(), color=colors_map.get(sentiment, '#95a5a6'))
        for bar in bars:
            height = bar.get_height()
            if height > 0:
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{int(height)}', ha='center', va='bottom', fontsize=7)
    
    ax.set_xlabel('Language', fontsize=9, fontweight='bold')
    ax.set_ylabel('Count', fontsize=9, fontweight='bold')
    ax.set_title('Sentiment by Language', fontsize=10, fontweight='bold', pad=8)
    ax.set_xticks(x)
    ax.set_xticklabels([lang.upper() for lang in sentiment_by_lang.index], fontsize=8)
    ax.legend(loc='upper right', fontsize=7)
    ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

def create_theme_by_lang_chart(df, output_path):
    """Create compact theme by language bar chart"""
    theme_by_lang = pd.crosstab(df['lang'], df['theme'])
    
    fig, ax = plt.subplots(figsize=(3.5, 2.5))
    x = np.arange(len(theme_by_lang.index))
    width = 0.12
    
    theme_colors_map = {
        'Product': '#0077b5', 'Price': '#00a0dc', 'Delivery': '#005885',
        'Service': '#0073b1', 'Overall': '#666666'
    }
    
    for i, theme in enumerate(theme_by_lang.columns):
        offset = (i - 2) * width
        ax.bar(x + offset, theme_by_lang[theme], width,
              label=theme, color=theme_colors_map.get(theme, '#95a5a6'))
    
    ax.set_xlabel('Language', fontsize=9, fontweight='bold')
    ax.set_ylabel('Count', fontsize=9, fontweight='bold')
    ax.set_title('Theme by Language', fontsize=10, fontweight='bold', pad=8)
    ax.set_xticks(x)
    ax.set_xticklabels([lang.upper() for lang in theme_by_lang.index], fontsize=8)
    ax.legend(loc='upper right', fontsize=6, ncol=2)
    ax.grid(axis='y', alpha=0.3, linestyle='--', linewidth=0.5)
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

def create_sentiment_theme_heatmap(df, output_path):
    """Create compact sentiment-theme heatmap"""
    sentiment_theme = pd.crosstab(df['sentiment'], df['theme'])
    
    fig, ax = plt.subplots(figsize=(4, 2.5))
    im = ax.imshow(sentiment_theme.values, cmap='Blues', aspect='auto')
    
    ax.set_xticks(np.arange(len(sentiment_theme.columns)))
    ax.set_yticks(np.arange(len(sentiment_theme.index)))
    ax.set_xticklabels(sentiment_theme.columns, fontsize=8)
    ax.set_yticklabels([s.capitalize() for s in sentiment_theme.index], fontsize=8)
    
    for i in range(len(sentiment_theme.index)):
        for j in range(len(sentiment_theme.columns)):
            text = ax.text(j, i, sentiment_theme.iloc[i, j],
                          ha="center", va="center", color="white", fontweight='bold', fontsize=8)
    
    ax.set_title('Sentiment × Theme', fontsize=10, fontweight='bold', pad=8)
    ax.set_xlabel('Theme', fontsize=9, fontweight='bold')
    ax.set_ylabel('Sentiment', fontsize=9, fontweight='bold')
    
    plt.tight_layout()
    plt.savefig(output_path, dpi=150, bbox_inches='tight', facecolor='white')
    plt.close()
    return output_path

# ============================================================================
# PDF Generation with Two-Column Layout
# ============================================================================

class ColumnFlowable(Flowable):
    """Custom flowable that contains a list of flowables for a column"""
    def __init__(self, flowables, width):
        Flowable.__init__(self)
        self.flowables = flowables
        self.width = width
        self.height = 0
        
    def wrap(self, availWidth, availHeight):
        self.width = min(self.width, availWidth)
        # Calculate total height needed
        total_height = 0
        for flowable in self.flowables:
            w, h = flowable.wrap(self.width, availHeight - total_height)
            total_height += h
        self.height = total_height
        return (self.width, min(total_height, availHeight))
    
    def draw(self):
        canvas = self.canv
        y = self.height
        for flowable in self.flowables:
            w, h = flowable.wrap(self.width, 9999)
            if h > 0:
                flowable.drawOn(canvas, 0, y - h)
                y -= h

class TwoColumnDoc(BaseDocTemplate):
    """Custom document with two-column frames"""
    def __init__(self, filename, **kwargs):
        BaseDocTemplate.__init__(self, filename, **kwargs)
        
        left_frame = Frame(
            MARGIN, MARGIN, COLUMN_WIDTH, COLUMN_HEIGHT,
            leftPadding=4/72.0*inch, rightPadding=4/72.0*inch,
            topPadding=4/72.0*inch, bottomPadding=4/72.0*inch,
            id='left'
        )
        
        right_frame = Frame(
            MARGIN + COLUMN_WIDTH + COLUMN_GUTTER, MARGIN,
            COLUMN_WIDTH, COLUMN_HEIGHT,
            leftPadding=4/72.0*inch, rightPadding=4/72.0*inch,
            topPadding=4/72.0*inch, bottomPadding=4/72.0*inch,
            id='right'
        )
        
        template = PageTemplate(id='TwoCol', frames=[left_frame, right_frame])
        self.addPageTemplates([template])

def create_pdf_report(df):
    """Create the dense two-column PDF report"""
    
    # Create output directory
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    os.makedirs(os.path.join(OUTPUT_DIR, "charts"), exist_ok=True)
    
    # Generate all charts
    print("Generating compact charts...")
    chart_dir = os.path.join(OUTPUT_DIR, "charts")
    sentiment_pie = create_sentiment_pie_chart(df, os.path.join(chart_dir, "sentiment_pie.png"))
    theme_pie = create_theme_pie_chart(df, os.path.join(chart_dir, "theme_pie.png"))
    sentiment_lang = create_sentiment_by_lang_chart(df, os.path.join(chart_dir, "sentiment_lang.png"))
    theme_lang = create_theme_by_lang_chart(df, os.path.join(chart_dir, "theme_lang.png"))
    heatmap = create_sentiment_theme_heatmap(df, os.path.join(chart_dir, "heatmap.png"))
    
    # Create PDF document with minimal margins
    doc = SimpleDocTemplate(
        OUTPUT_FILE, 
        pagesize=PAGE_SIZE,
        rightMargin=MARGIN,
        leftMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN
    )
    
    # Container for content - will use tables for two-column layout
    story = []
    
    # Define compact styles
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'Title',
        parent=styles['Heading1'],
        fontSize=16,
        textColor=LINKEDIN_BLUE,
        spaceAfter=4/72.0*inch,
        alignment=TA_LEFT,
        fontName='Helvetica-Bold',
        leading=18
    )
    
    subtitle_style = ParagraphStyle(
        'Subtitle',
        parent=styles['Normal'],
        fontSize=8,
        textColor=LINKEDIN_TEXT_LIGHT,
        spaceAfter=6/72.0*inch,
        alignment=TA_LEFT,
        leading=10
    )
    
    heading_style = ParagraphStyle(
        'Heading',
        parent=styles['Heading2'],
        fontSize=12,
        textColor=LINKEDIN_TEXT,
        spaceAfter=4/72.0*inch,
        spaceBefore=6/72.0*inch,
        fontName='Helvetica-Bold',
        leading=14
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontSize=9,
        textColor=LINKEDIN_TEXT,
        spaceAfter=3/72.0*inch,
        leading=11,
        alignment=TA_LEFT
    )
    
    compact_body = ParagraphStyle(
        'CompactBody',
        parent=styles['Normal'],
        fontSize=8.5,
        textColor=LINKEDIN_TEXT,
        spaceAfter=2/72.0*inch,
        leading=10
    )
    
    insight_style = ParagraphStyle(
        'Insight',
        parent=styles['Normal'],
        fontSize=8.5,
        textColor=LINKEDIN_TEXT,
        spaceAfter=4/72.0*inch,
        leading=10,
        leftIndent=6/72.0*inch,
        backColor=LINKEDIN_BLUE_LIGHT,
        borderPadding=4/72.0*inch
    )
    
    # ========================================================================
    # PAGE 1 - Two Column Layout using Table
    # ========================================================================
    
    # Calculate metrics
    total_reviews = len(df)
    positive_count = (df['sentiment'] == 'positive').sum()
    negative_count = (df['sentiment'] == 'negative').sum()
    neutral_count = (df['sentiment'] == 'neutral').sum()
    
    positive_pct = (positive_count / total_reviews) * 100
    negative_pct = (negative_count / total_reviews) * 100
    neutral_pct = (neutral_count / total_reviews) * 100
    
    # Left column content
    left_col_content = []
    left_col_content.append(Paragraph("Review Sentiment & Theme Analysis", title_style))
    left_col_content.append(Paragraph("(3,000 Reviews)", subtitle_style))
    left_col_content.append(Paragraph("Bilingual (FR+EN), GPT-4o-mini", subtitle_style))
    left_col_content.append(Spacer(1, 4/72.0*inch))
    
    # Key Metrics Table
    metrics_data = [
        ['Total', f'{total_reviews:,}'],
        ['Positive', f'{positive_pct:.1f}%'],
        ['Negative', f'{negative_pct:.1f}%'],
        ['Neutral', f'{neutral_pct:.1f}%']
    ]
    
    metrics_table = Table(metrics_data, colWidths=[COLUMN_WIDTH*0.4, COLUMN_WIDTH*0.6])
    metrics_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), LINKEDIN_BLUE),
        ('TEXTCOLOR', (0, 0), (0, -1), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 2/72.0*inch),
        ('RIGHTPADDING', (0, 0), (-1, -1), 2/72.0*inch),
        ('TOPPADDING', (0, 0), (-1, -1), 2/72.0*inch),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2/72.0*inch),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.grey),
        ('BACKGROUND', (1, 0), (1, -1), LINKEDIN_BG),
    ]))
    left_col_content.append(metrics_table)
    left_col_content.append(Spacer(1, 4/72.0*inch))
    
    # Sentiment Pie Chart
    img1 = Image(sentiment_pie, width=COLUMN_WIDTH*0.85, height=COLUMN_WIDTH*0.85)
    left_col_content.append(img1)
    left_col_content.append(Spacer(1, 3/72.0*inch))
    
    # Insight
    insight_text = f"<b>Insight:</b> Most comments are negative ({negative_pct:.1f}%), mainly about product issues."
    left_col_content.append(Paragraph(insight_text, insight_style))
    
    # Right column content
    right_col_content = []
    right_col_content.append(Spacer(1, 20/72.0*inch))  # Align with title
    
    # Theme Pie Chart
    img2 = Image(theme_pie, width=COLUMN_WIDTH*0.85, height=COLUMN_WIDTH*0.85)
    right_col_content.append(img2)
    right_col_content.append(Spacer(1, 3/72.0*inch))
    
    # Theme info
    theme_counts = df['theme'].value_counts()
    most_common_theme = theme_counts.index[0]
    most_common_theme_pct = (theme_counts[most_common_theme] / total_reviews) * 100
    theme_text = f"<b>Top Theme:</b> {most_common_theme} ({most_common_theme_pct:.1f}%)"
    right_col_content.append(Paragraph(theme_text, compact_body))
    
    # Create two-column layout using Table with ColumnFlowable
    left_col_flowable = ColumnFlowable(left_col_content, COLUMN_WIDTH)
    right_col_flowable = ColumnFlowable(right_col_content, COLUMN_WIDTH)
    
    page1_table = Table([[left_col_flowable, right_col_flowable]], 
                       colWidths=[COLUMN_WIDTH, COLUMN_WIDTH])
    page1_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (0, -1), COLUMN_GUTTER),
        ('RIGHTPADDING', (1, 0), (1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(page1_table)
    story.append(PageBreak())
    
    # ========================================================================
    # PAGE 2 - Two Column Layout using Table
    # ========================================================================
    
    # Left column content
    left_col_content2 = []
    left_col_content2.append(Paragraph("Language Comparison", heading_style))
    left_col_content2.append(Spacer(1, 2/72.0*inch))
    
    # Two bar charts stacked
    img3 = Image(sentiment_lang, width=COLUMN_WIDTH*0.9, height=COLUMN_WIDTH*0.35)
    img4 = Image(theme_lang, width=COLUMN_WIDTH*0.9, height=COLUMN_WIDTH*0.35)
    
    chart_table = Table([[img3], [img4]], colWidths=[COLUMN_WIDTH*0.9])
    chart_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (-1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 2/72.0*inch),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2/72.0*inch),
    ]))
    left_col_content2.append(chart_table)
    left_col_content2.append(Spacer(1, 3/72.0*inch))
    
    # Key observation
    fr_negative = len(df[(df['lang'] == 'fr') & (df['sentiment'] == 'negative')])
    fr_total = len(df[df['lang'] == 'fr'])
    fr_product = len(df[(df['lang'] == 'fr') & (df['theme'] == 'Product')])
    fr_product_pct = (fr_product / fr_total) * 100
    
    observation_text = (
        f"<b>Key Observation:</b> French reviews show more negativity "
        f"(≈{fr_product_pct:.0f}% product-related), English reviews have higher "
        f"satisfaction in delivery & service."
    )
    left_col_content2.append(Paragraph(observation_text, insight_style))
    
    # Right column content
    right_col_content2 = []
    right_col_content2.append(Paragraph("Sentiment × Theme Analysis", heading_style))
    right_col_content2.append(Spacer(1, 2/72.0*inch))
    
    # Heatmap
    img5 = Image(heatmap, width=COLUMN_WIDTH*0.9, height=COLUMN_WIDTH*0.45)
    right_col_content2.append(img5)
    right_col_content2.append(Spacer(1, 3/72.0*inch))
    
    # Analysis note
    negative_product = len(df[(df['sentiment'] == 'negative') & (df['theme'] == 'Product')])
    analysis_text = (
        f"<b>Analysis:</b> Negative sentiment dominates Product category "
        f"(≈{negative_product} reviews). Price and Delivery show relatively "
        f"balanced opinions."
    )
    right_col_content2.append(Paragraph(analysis_text, insight_style))
    right_col_content2.append(Spacer(1, 3/72.0*inch))
    
    # Key Insights
    right_col_content2.append(Paragraph("Key Insights", heading_style))
    
    most_common_sentiment = df['sentiment'].value_counts().index[0]
    most_common_sentiment_pct = (df['sentiment'] == most_common_sentiment).sum() / len(df) * 100
    most_common_theme = df['theme'].value_counts().index[0]
    most_common_theme_pct = (df['theme'] == most_common_theme).sum() / len(df) * 100
    lang_counts = df['lang'].value_counts()
    most_common_lang = lang_counts.index[0]
    most_common_lang_count = lang_counts[most_common_lang]
    
    insights = [
        f"• Most common sentiment: {most_common_sentiment.capitalize()} ({most_common_sentiment_pct:.1f}%)",
        f"• Most discussed theme: {most_common_theme} ({most_common_theme_pct:.1f}%)",
        f"• Most reviews in: {most_common_lang.upper()} ({most_common_lang_count:,} reviews)"
    ]
    
    for insight in insights:
        right_col_content2.append(Paragraph(insight, compact_body))
    
    right_col_content2.append(Spacer(1, 3/72.0*inch))
    
    # Sample Reviews
    right_col_content2.append(Paragraph("Sample Reviews", heading_style))
    
    samples = []
    for sentiment in ['positive', 'negative', 'neutral']:
        sample_df = df[df['sentiment'] == sentiment]
        if len(sample_df) > 0:
            sample = sample_df.sample(1).iloc[0]
            samples.append(sample)
    
    for i, sample in enumerate(samples[:3], 1):
        review_text = sample['text'][:140] + "..." if len(sample['text']) > 140 else sample['text']
        sample_text = (
            f"<b>[{sample['lang'].upper()}|{sample['sentiment'].upper()}|{sample['theme']}]</b> "
            f"{review_text}"
        )
        right_col_content2.append(Paragraph(sample_text, compact_body))
        right_col_content2.append(Spacer(1, 2/72.0*inch))
    
    # Footer
    right_col_content2.append(Spacer(1, 3/72.0*inch))
    footer_text = "<i>Generated using OpenAI GPT-4o-mini | Visualization by Tao Wang</i>"
    right_col_content2.append(Paragraph(footer_text, ParagraphStyle(
        'Footer',
        parent=styles['Normal'],
        fontSize=7,
        textColor=LINKEDIN_TEXT_LIGHT,
        alignment=TA_CENTER
    )))
    
    # Create two-column layout for page 2
    left_col_flowable2 = ColumnFlowable(left_col_content2, COLUMN_WIDTH)
    right_col_flowable2 = ColumnFlowable(right_col_content2, COLUMN_WIDTH)
    
    page2_table = Table([[left_col_flowable2, right_col_flowable2]], 
                       colWidths=[COLUMN_WIDTH, COLUMN_WIDTH])
    page2_table.setStyle(TableStyle([
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ('LEFTPADDING', (0, 0), (-1, -1), 0),
        ('RIGHTPADDING', (0, 0), (0, -1), COLUMN_GUTTER),
        ('RIGHTPADDING', (1, 0), (1, -1), 0),
        ('TOPPADDING', (0, 0), (-1, -1), 0),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 0),
    ]))
    story.append(page2_table)
    
    # Build PDF
    print(f"Generating dense PDF: {OUTPUT_FILE}")
    doc.build(story)
    print(f"[OK] PDF report generated successfully: {OUTPUT_FILE}")

# ============================================================================
# Main Execution
# ============================================================================

def main():
    """Main execution function"""
    print("=" * 70)
    print("Dense LinkedIn PDF Report Generator")
    print("=" * 70)
    print(f"Page size: {PAGE_SIZE[0]/inch*72:.0f}pt x {PAGE_SIZE[1]/inch*72:.0f}pt (landscape)")
    print(f"Column width: {COLUMN_WIDTH/inch*72:.1f}pt")
    
    # Load data
    print(f"\n[1] Loading data from {INPUT_FILE}...")
    try:
        df = load_data()
        print(f"[OK] Loaded {len(df)} reviews")
    except Exception as e:
        print(f"[ERROR] Error: {e}")
        return
    
    # Generate PDF
    print(f"\n[2] Generating dense PDF report...")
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

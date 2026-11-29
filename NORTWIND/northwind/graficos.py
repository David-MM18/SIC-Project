import matplotlib
matplotlib.use('TkAgg') #soporte para mostrar gráficos en ventanas separadas en linux
import os
import pandas as pd
import matplotlib.pyplot as plt
from config import GRAFICOS
from northwind.calculos import calcular_top_ordenes, calcular_top_productos, calcular_top_beneficio, calcular_top_recaudado


def _hint(fig):
    fig.text(0.5, 0.01, '>> Presiona ESC para volver al menú <<', ha='center', fontsize=10, style='italic', color='gray')


def crear_grafico(df, titulo, tono, xlabel, ylabel, filename=None, vertical=False):
    col0, col1 = df.columns
    fig, ax = plt.subplots(figsize=(10, 5.5))

    if vertical:
        df.plot(x=col0, y=col1, kind='bar', ax=ax, legend=False, color=tono)
        ax.tick_params(axis='x', rotation=45)
        ax.grid(axis='y', alpha=0.3)
        ax.set_ylim(0, df[col1].max() * 1.18)
        for cont in ax.containers:
            ax.bar_label(cont, fmt='{:,.0f}', rotation=90, padding=3, fontsize=8) # type: ignore
    else:
        df.plot(x=col0, y=col1, kind='barh', ax=ax, legend=False, color=tono)
        ax.grid(axis='x', alpha=0.3)
        for cont in ax.containers:
            ax.bar_label(cont, fmt='{:,.0f}', padding=3, fontsize=9) # type: ignore

    ax.set_title(titulo, fontsize=14, fontweight='bold')
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    _hint(fig)
    fig.tight_layout(rect=(0, 0.05, 1, 1))

    if filename:
        fig.savefig(os.path.join(GRAFICOS, filename), dpi=150, bbox_inches='tight')
    return fig


def _total_por_categoria(df_full, columna):
    """Suma `columna` agrupando por categoría, ordenado de menor a mayor."""
    return df_full.groupby('CategoryName', as_index=False)[columna].sum().sort_values(columna)


def op_top_ordenes(ctx):
    df = calcular_top_ordenes(ctx['dfs'])
    return crear_grafico(df, 'Empleados Que Más Órdenes Cerraron', 'orange', 'Órdenes Cerradas', 'Empleado', 'TopVendedores.png')

def op_top_productos(ctx):
    df = calcular_top_productos(ctx['dfs'])
    return crear_grafico(df, 'Top 10 Productos Más Vendidos', 'green', 'Total de Unidades Vendidas', 'Artículo', 'TopArticulosVendidos.png')

def op_top_beneficio(ctx):
    df = calcular_top_beneficio(ctx['dfs'])
    return crear_grafico(df, 'Top 10 Productos con Mayor Beneficio ($)', 'darkblue', 'Ganancia ($)', 'Artículo', 'TopGananciaArticulos.png')

def op_top_recaudado(ctx):
    df = calcular_top_recaudado(ctx['dfs'])
    return crear_grafico(df, 'Empleados Que Más Dinero Recaudaron', 'darkred', 'Recaudado ($)', 'Empleado', 'TopRecaudados.png')

def op_ventas_mes(ctx):
    df_full = ctx['df_full']
    serie = (df_full.dropna(subset=['OrderDate']).set_index('OrderDate').sort_index()['LineTotal'].resample('ME').sum())
    fig, ax = plt.subplots(figsize=(11, 4.5))
    serie.plot(ax=ax, marker='o', color='teal', linewidth=2)
    ax.set_title('Importe Total por Mes', fontsize=14, fontweight='bold')
    ax.set_ylabel('LineTotal ($)')
    ax.set_xlabel('Mes')
    ax.grid(alpha=.3)
    _hint(fig)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(GRAFICOS, 'VentasPorMes.png'), dpi=150, bbox_inches='tight')
    return fig


def op_importe_categoria(ctx):
    df = _total_por_categoria(ctx['df_full'], 'LineTotal')
    return crear_grafico(df, 'Importe por Categoría', 'coral', 'Categoría', 'Importe ($)', 'ImportePorCategoria.png', vertical=True)


def op_top_paises(ctx):
    df_full = ctx['df_full']
    pedidos = df_full.groupby('Country')['OrderID'].nunique().nlargest(10)
    importes = df_full.groupby('Country')['LineTotal'].sum()
    df = pd.DataFrame({'Pedidos': pedidos, 'Importe': importes.loc[pedidos.index]})
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.scatter(df['Pedidos'], df['Importe'], s=140, color='slateblue', alpha=0.85, edgecolors='white', linewidths=1.5, zorder=3)
    for pais, fila in df.iterrows():
        ax.annotate(pais, (fila['Pedidos'], fila['Importe']), textcoords='offset points', xytext=(0, 10), ha='center', fontsize=9) # type: ignore
    ax.set_title('Top 10 Países: Pedidos vs Importe Recaudado', fontsize=14, fontweight='bold')
    ax.set_xlabel('Número de pedidos')
    ax.set_ylabel('Importe recaudado ($)')
    ax.set_ylim(0, df['Importe'].max() * 1.18)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f'{v:,.0f}')) # type: ignore
    ax.grid(alpha=0.3, zorder=0)
    _hint(fig)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(os.path.join(GRAFICOS, 'TopPaisesPedidos.png'), dpi=150, bbox_inches='tight')
    return fig

def op_unidades_categoria(ctx):
    df = _total_por_categoria(ctx['df_full'], 'Quantity')
    return crear_grafico(df, 'Unidades Vendidas por Categoría', 'mediumpurple', 'Categoría', 'Unidades vendidas', 'UnidadesPorCategoria.png', vertical=True)
